import argparse
import csv
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("D:/ROSSWELL FULL")
INDEX = ROOT / "00_INDEX"
MANIFEST = INDEX / "digital_objects.tsv"
STATUS = INDEX / "download_status.jsonl"
LOCAL_IMPORTS = INDEX / "local_imports.tsv"


def now():
    return datetime.now(timezone.utc).isoformat()


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def signature_kind(path):
    suffix = path.suffix.lower()
    try:
        with path.open("rb") as stream:
            head = stream.read(64)
    except OSError:
        return "unreadable"
    if head.startswith(b"%PDF-"):
        return "pdf"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if head[:4] in (b"II*\x00", b"MM\x00*"):
        return "tiff"
    if b"ftyp" in head[:32]:
        return "mp4_or_isobmff"
    if head.startswith(b"ID3") or head[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return "mp3_or_mpeg"
    if suffix in {".json", ".tsv", ".txt", ".md", ".html", ".csv"}:
        return "text_or_structured"
    return "unclassified"


def size_is_reliable(expected):
    return expected > 4096 and expected != 2147483647


def load_rows():
    with MANIFEST.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def load_latest_status():
    latest = {}
    malformed = 0
    if not STATUS.exists():
        return latest, malformed
    for line in STATUS.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            item = json.loads(line)
            if item.get("relative_path"):
                latest[item["relative_path"]] = item
        except json.JSONDecodeError:
            malformed += 1
    return latest, malformed


def load_import_hashes():
    hashes = {}
    if not LOCAL_IMPORTS.exists():
        return hashes
    with LOCAL_IMPORTS.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            hashes[row["destination_path"]] = row.get("sha256", "")
    return hashes


def write_tsv(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Read-only Roswell archive integrity report.")
    parser.add_argument("--hash-all", action="store_true", help="Hash every archive file, not only files already recorded in provenance logs.")
    args = parser.parse_args()

    rows = load_rows()
    statuses, malformed_status_lines = load_latest_status()
    imported_hashes = load_import_hashes()
    object_results = []
    status_counts = defaultdict(int)
    hash_groups = defaultdict(list)
    actual_bytes = 0

    for row in rows:
        relative = row["relative_path"]
        path = ROOT / relative
        partial = Path(str(path) + ".part")
        status = statuses.get(relative, {})
        if path.exists():
            actual_size = path.stat().st_size
            actual_bytes += actual_size
            expected = int(row.get("catalogue_bytes") or 0)
            reliable_size = size_is_reliable(expected)
            known_hash = status.get("sha256") or imported_hashes.get(relative, "")
            if args.hash_all or not known_hash:
                known_hash = sha256(path)
            provenance_hash = status.get("sha256") or imported_hashes.get(relative, "")
            provenance_hash_match = not provenance_hash or provenance_hash == known_hash
            size_match = not reliable_size or expected == actual_size
            kind = signature_kind(path)
            status_name = "present"
            if status.get("status") == "error":
                status_name = "present_after_error"
            status_counts[status_name] += 1
            object_result = {
                "relative_path": relative,
                "record_naid": row["record_naid"],
                "object_id": row["object_id"],
                "catalogue_bytes": expected,
                "actual_bytes": actual_size,
                "size_match": size_match,
                "sha256": known_hash,
                "provenance_hash_match": provenance_hash_match,
                "signature": kind,
                "status_log": status.get("status", ""),
                "status_error": status.get("error", ""),
            }
            if known_hash:
                hash_groups[known_hash].append(relative)
        elif partial.exists():
            partial_size = partial.stat().st_size
            status_counts["partial"] += 1
            object_result = {
                "relative_path": relative,
                "record_naid": row["record_naid"],
                "object_id": row["object_id"],
                "catalogue_bytes": int(row.get("catalogue_bytes") or 0),
                "actual_bytes": partial_size,
                "size_match": False,
                "sha256": "",
                "provenance_hash_match": False,
                "signature": "partial",
                "status_log": status.get("status", ""),
                "status_error": status.get("error", ""),
            }
        else:
            status_counts["missing"] += 1
            object_result = {
                "relative_path": relative,
                "record_naid": row["record_naid"],
                "object_id": row["object_id"],
                "catalogue_bytes": int(row.get("catalogue_bytes") or 0),
                "actual_bytes": 0,
                "size_match": False,
                "sha256": "",
                "provenance_hash_match": False,
                "signature": "missing",
                "status_log": status.get("status", ""),
                "status_error": status.get("error", ""),
            }
        object_results.append(object_result)

    object_fields = [
        "relative_path",
        "record_naid",
        "object_id",
        "catalogue_bytes",
        "actual_bytes",
        "size_match",
        "sha256",
        "provenance_hash_match",
        "signature",
        "status_log",
        "status_error",
    ]
    write_tsv(INDEX / "object_integrity.tsv", object_results, object_fields)

    missing = [row for row in object_results if row["signature"] in {"missing", "partial"}]
    mismatches = [row for row in object_results if row["signature"] not in {"missing", "partial"} and not row["size_match"]]
    write_tsv(INDEX / "missing_or_partial_objects.tsv", missing, object_fields)
    write_tsv(INDEX / "catalogue_size_mismatches.tsv", mismatches, object_fields)

    # The complete file manifest includes index files and imported derivatives as well
    # as the NARA objects. This is intentionally read-only with respect to source files.
    all_files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.name.endswith(".part"):
            continue
        relative = path.relative_to(ROOT).as_posix()
        known_hash = imported_hashes.get(relative, "")
        for item in object_results:
            if item["relative_path"] == relative:
                known_hash = item["sha256"]
                break
        if args.hash_all or not known_hash:
            known_hash = sha256(path)
        all_files.append({
            "relative_path": relative,
            "bytes": path.stat().st_size,
            "sha256": known_hash,
            "signature": signature_kind(path),
        })
    write_tsv(INDEX / "archive_file_manifest.tsv", all_files, ["relative_path", "bytes", "sha256", "signature"])

    all_hash_groups = defaultdict(list)
    for item in all_files:
        if item["sha256"]:
            all_hash_groups[item["sha256"]].append(item["relative_path"])
    duplicate_rows = []
    for digest, paths in sorted(all_hash_groups.items()):
        if len(paths) > 1:
            for path in paths:
                duplicate_rows.append({"sha256": digest, "duplicate_count": len(paths), "relative_path": path})
    write_tsv(INDEX / "duplicate_files.tsv", duplicate_rows, ["sha256", "duplicate_count", "relative_path"])

    report = {
        "generated_at": now(),
        "root": str(ROOT),
        "manifest_rows": len(rows),
        "status_log_entries": len(statuses),
        "malformed_status_lines": malformed_status_lines,
        "object_status_counts": dict(sorted(status_counts.items())),
        "present_object_bytes": actual_bytes,
        "size_mismatch_count": len(mismatches),
        "missing_or_partial_count": len(missing),
        "duplicate_hash_groups": sum(1 for paths in all_hash_groups.values() if len(paths) > 1),
        "duplicate_file_rows": len(duplicate_rows),
        "hash_all": args.hash_all,
        "outputs": [
            "00_INDEX/object_integrity.tsv",
            "00_INDEX/missing_or_partial_objects.tsv",
            "00_INDEX/catalogue_size_mismatches.tsv",
            "00_INDEX/archive_file_manifest.tsv",
            "00_INDEX/duplicate_files.tsv",
        ],
        "limitations": [
            "A catalogue size mismatch is not by itself corruption; NARA metadata and served bytes differ for some objects.",
            "A catalogue record without a digitalObjects entry remains a catalogue/physical holding lead in 99_UNAVAILABLE_OR_NOT_DIGITIZED.",
            "Known hashes from download_status.jsonl and local_imports.tsv are provenance values; use --hash-all for a fresh whole-archive hash pass.",
        ],
    }
    (INDEX / "archive_integrity_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
