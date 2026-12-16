import csv
import hashlib
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path("D:/ROSSWELL FULL")
MANIFEST = ROOT / "00_INDEX/digital_objects.tsv"
STATUS = ROOT / "00_INDEX/download_status.jsonl"
LOCK = threading.Lock()
WORKERS = int(os.environ.get("ROSWELL_WORKERS", "4"))
RETRIES = 5


def now():
    return datetime.now(timezone.utc).isoformat()


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_status(result):
    with LOCK:
        STATUS.parent.mkdir(parents=True, exist_ok=True)
        with STATUS.open("a", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")


def result_base(row):
    return {
        "time": now(),
        "relative_path": row["relative_path"],
        "record_naid": row["record_naid"],
        "object_id": row["object_id"],
        "url": row["source_url"],
        "catalogue_bytes": int(row.get("catalogue_bytes") or 0),
    }


def size_is_reliable(expected):
    # 1234 and 2147483647 are catalogue sentinel values in this corpus.
    return expected > 4096 and expected != 2147483647


def download(row):
    result = result_base(row)
    destination = ROOT / row["relative_path"]
    partial = Path(str(destination) + ".part")
    destination.parent.mkdir(parents=True, exist_ok=True)
    expected = result["catalogue_bytes"]
    reliable_size = size_is_reliable(expected)
    if destination.exists():
        result.update({
            "status": "verified_existing",
            "bytes": destination.stat().st_size,
            "sha256": sha256(destination),
            "size_match": not reliable_size or expected == destination.stat().st_size,
        })
        return result
    error = None
    for attempt in range(1, RETRIES + 1):
        try:
            offset = partial.stat().st_size if partial.exists() else 0
            if reliable_size and offset > expected:
                partial.unlink()
                offset = 0
            headers = {"User-Agent": "RoswellArchiveResearch/1.0"}
            if offset:
                headers["Range"] = f"bytes={offset}-"
            request = Request(row["source_url"], headers=headers)
            with urlopen(request, timeout=600) as response:
                content_type = (response.headers.get("Content-Type") or "").lower()
                if content_type.startswith("text/html"):
                    raise RuntimeError("unexpected HTML response for media object")
                append = bool(offset and getattr(response, "status", 200) == 206)
                with partial.open("ab" if append else "wb") as output:
                    while True:
                        block = response.read(4 * 1024 * 1024)
                        if not block:
                            break
                        output.write(block)
            os.replace(partial, destination)
            actual = destination.stat().st_size
            result.update({
                "status": "downloaded",
                "attempt": attempt,
                "bytes": actual,
                "sha256": sha256(destination),
                "size_match": not reliable_size or expected == actual,
                "content_type": content_type,
            })
            return result
        except HTTPError as exc:
            # A killed process can leave a complete or overlong .part file.
            # NARA then answers a Range request with 416; restart that object
            # from byte zero rather than logging a permanent failure.
            if exc.code == 416 and partial.exists():
                partial.unlink()
                error = repr(exc)
                if attempt < RETRIES:
                    continue
            else:
                error = repr(exc)
            if attempt < RETRIES:
                time.sleep(min(60, 2 ** attempt))
        except Exception as exc:
            error = repr(exc)
            if attempt < RETRIES:
                time.sleep(min(60, 2 ** attempt))
    result.update({"status": "error", "error": error})
    return result


def main():
    with MANIFEST.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    completed = {}
    if STATUS.exists():
        for line in STATUS.read_text(encoding="utf-8").splitlines():
            try:
                item = json.loads(line)
                if item.get("status") in {"downloaded", "verified_existing"}:
                    completed[item.get("relative_path")] = item
            except Exception:
                pass
    pending = [row for row in rows if row["relative_path"] not in completed or not (ROOT / row["relative_path"]).exists()]
    print(f"{now()} total={len(rows)} pending={len(pending)} workers={WORKERS}", flush=True)
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(download, row) for row in pending]
        for number, future in enumerate(as_completed(futures), 1):
            result = future.result()
            write_status(result)
            if number % 25 == 0 or result["status"] == "error":
                print(f"{now()} {number}/{len(pending)} {result['status']} {result['relative_path']}", flush=True)
    print(f"{now()} complete", flush=True)


if __name__ == "__main__":
    main()
