import csv
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path("D:/ROSSWELL FULL")
INDEX = ROOT / "00_INDEX"
LEGACY = INDEX / "LEGACY_RESEARCH"
IMPORT_LOG = INDEX / "local_imports.tsv"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_preserving(source, destination):
    source, destination = Path(source), Path(destination)
    if not source.exists():
        return None
    destination.parent.mkdir(parents=True, exist_ok=True)
    source_hash = sha256(source)
    if destination.exists():
        if destination.stat().st_size != source.stat().st_size or sha256(destination) != source_hash:
            raise RuntimeError("different existing destination: " + str(destination))
    else:
        shutil.copy2(source, destination)
    return {
        "source_path": str(source),
        "destination_path": destination.relative_to(ROOT).as_posix(),
        "bytes": destination.stat().st_size,
        "sha256": source_hash,
        "classification": "legacy_provenance_import",
    }


JUICE = Path("D:/THE JUICE/UAP-public-records-research-2026-12-07")
CORPUS = Path("D:/UAP_CORPUS")

sources = [
    (
        JUICE / "ORIGINAL_FILES/ORIGINAL_DOWNLOAD_MANIFEST.json",
        LEGACY / "ORIGINAL_DOWNLOAD_MANIFEST.json",
    ),
    (
        JUICE / "ORIGINAL_FILES/ORIGINAL_FILE_VALIDATION.json",
        LEGACY / "ORIGINAL_FILE_VALIDATION.json",
    ),
    (
        JUICE / "ORIGINAL_FILES/ORIGINAL_FILE_VALIDATION.txt",
        LEGACY / "ORIGINAL_FILE_VALIDATION.txt",
    ),
    (
        JUICE / "SOURCE_MANIFEST.tsv",
        LEGACY / "SOURCE_MANIFEST.tsv",
    ),
    (
        JUICE / "VIDEO_REFERENCES.tsv",
        LEGACY / "VIDEO_REFERENCES.tsv",
    ),
    (
        JUICE / "VIDEO_REFERENCES.md",
        LEGACY / "VIDEO_REFERENCES.md",
    ),
    (
        JUICE / "00_SHARED_SOURCES/01_NARA/nara_focus_metadata.txt",
        LEGACY / "nara_focus_metadata.txt",
    ),
    (
        JUICE / "00_SHARED_SOURCES/01_NARA/nara_json_summary.txt",
        LEGACY / "nara_json_summary.txt",
    ),
    (
        JUICE / "00_SHARED_SOURCES/01_NARA/nara_records.tsv",
        LEGACY / "nara_records.tsv",
    ),
    (
        JUICE / "00_SHARED_SOURCES/01_NARA/nara_records_report.txt",
        LEGACY / "nara_records_report.txt",
    ),
    (
        JUICE / "00_SHARED_SOURCES/01_NARA/selected_nara_meta.txt",
        LEGACY / "selected_nara_meta.txt",
    ),
    (
        CORPUS / "06_NARA_RG615/UNDATED__CATALOG__NOID__catalog-export-17618564.json",
        INDEX / "CATALOG/local-catalog-export-17618564.json",
    ),
    (
        CORPUS / "06_NARA_RG615/UNDATED__CATALOG__NOID__catalog-export-566658.json",
        INDEX / "CATALOG/local-catalog-export-566658.json",
    ),
    (
        CORPUS / "06_NARA_RG615/UNDATED__CATALOG__NOID__catalog-export-566843.json",
        INDEX / "CATALOG/local-catalog-export-566843.json",
    ),
]

existing = {}
if IMPORT_LOG.exists():
    with IMPORT_LOG.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            existing[row["destination_path"]] = row

added = []
for source, destination in sources:
    row = copy_preserving(source, destination)
    if row:
        existing[row["destination_path"]] = row
        added.append(row)

with IMPORT_LOG.open("w", encoding="utf-8", newline="") as stream:
    fields = ["source_path", "destination_path", "bytes", "sha256", "classification"]
    writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in sorted(existing.values(), key=lambda value: value["destination_path"]):
        writer.writerow(row)

print(json.dumps({"added": len(added), "total_import_records": len(existing)}, indent=2))
