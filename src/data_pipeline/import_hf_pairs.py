# /// script
# requires-python = ">=3.10"
# dependencies = ["duckdb==2.0.1"]
# ///
"""Tải hai snapshot Việt–Tày và gộp các cặp ứng viên trùng sau chuẩn hóa."""

import csv
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unicodedata
from urllib.request import urlopen

import duckdb


DATA = Path(__file__).resolve().parents[2] / "data"
RUN = "hf-tay-vi-6797450-45da252-v1"
REVISIONS = {
    "HeyDunaX/tay-vietnamese-nmt": "6797450bddb4838a2ab64ee52b005ed046f11f5e",
    "Thanhdat3010/tay-vi-datasets": "45da252cc1dbc03d2fbb81b0d3a006f5c0b527ca",
}


def save_checked(path, content):
    """Công bố file hoàn chỉnh, chỉ tái dùng file có cùng nội dung."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        temporary.write_bytes(content)
        try:
            os.link(temporary, path)
        except FileExistsError:
            if path.read_bytes() != content:
                raise ValueError(f"File hiện có khác nội dung: {path}")
    finally:
        temporary.unlink()


def fetch(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def mirror(repo, revision):
    metadata = json.loads(fetch(f"https://huggingface.co/api/datasets/{repo}/revision/{revision}?blobs=true"))
    if metadata["sha"] != revision:
        raise ValueError(f"Sai revision cho {repo}")
    files = {}
    for entry in sorted(metadata["siblings"], key=lambda item: item["rfilename"]):
        name = entry["rfilename"]
        path = DATA / "raw" / "huggingface" / repo / revision / name
        content = path.read_bytes() if path.exists() else fetch(
            f"https://huggingface.co/datasets/{repo}/resolve/{revision}/{name}"
        )
        sha256 = hashlib.sha256(content).hexdigest()
        if "lfs" in entry:
            valid = sha256 == entry["lfs"]["sha256"]
        else:
            header = f"blob {len(content)}\0".encode()
            valid = hashlib.sha1(header + content).hexdigest() == entry["blobId"]
        if not valid or len(content) != entry["size"]:
            raise ValueError(f"Checksum/kích thước sai: {path}")
        if not path.exists():
            save_checked(path, content)
        files[name] = {"path": str(path.relative_to(DATA)), "sha256": sha256, "bytes": len(content)}
    return {"revision": revision, "license_in_card": metadata.get("cardData", {}).get("license"), "files": files}


def normalize(text):
    text = unicodedata.normalize("NFC", text).casefold().strip()
    while text and unicodedata.category(text[-1]).startswith("P"):
        text = text[:-1].rstrip()
    return " ".join(text.split())


def save_jsonl(relative_path, records):
    buffer = io.BytesIO()
    count = 0
    for record in records:
        buffer.write((json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8"))
        count += 1
    content = buffer.getvalue()
    path = DATA / "interim" / RUN / relative_path
    save_checked(path, content)
    return {"path": str(path.relative_to(DATA)), "rows": count,
            "sha256": hashlib.sha256(content).hexdigest()}


def collect(pairs, repo, snapshot, exports):
    source = repo.split("/")[0]
    source_keys = set()
    for name, file in snapshot["files"].items():
        if not name.endswith(".parquet"):
            continue
        split = Path(name).name.split("-")[0]
        rows = duckdb.execute(
            "SELECT file_row_number, translation.tay, translation.viet "
            "FROM read_parquet(?, file_row_number=true) ORDER BY file_row_number",
            [str(DATA / file["path"])],
        ).fetchall()
        file.update(split=split, rows=len(rows))
        exports.append({
            "input": file["path"],
            **save_jsonl(Path(source) / f"{split}.jsonl", (
                {"translation": {"tay": tay, "viet": viet}} for _, tay, viet in rows
            )),
        })
        for index, tay, viet in rows:
            key = normalize(tay), normalize(viet)
            source_keys.add(key)
            if key not in pairs:
                pairs[key] = (tay, viet, {})
            occurrences = pairs[key][2]
            occurrences.setdefault(source, {}).setdefault(split, []).append(index + 1)
    return source_keys


def main():
    snapshots = {}
    pairs = {}
    key_sets = []
    exports = []
    for repo, revision in REVISIONS.items():
        snapshot = snapshots[repo] = mirror(repo, revision)
        keys = collect(pairs, repo, snapshot, exports)
        snapshot["unique_pairs"] = len(keys)
        key_sets.append(keys)

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(["tay_text", "vi_text", "sources", "occurrences", "source_rows", "training_approved"])
    total = 0
    merged = []
    for key in sorted(pairs):
        tay, viet, occurrences = pairs[key]
        count = sum(len(rows) for splits in occurrences.values() for rows in splits.values())
        total += count
        writer.writerow([tay, viet, "|".join(occurrences), count, json.dumps(occurrences), "false"])
        merged.append({"tay_text": tay, "vi_text": viet, "sources": list(occurrences),
                       "occurrences": count, "source_rows": occurrences, "training_approved": False})
    raw_rows = sum(file.get("rows", 0) for s in snapshots.values() for file in s["files"].values())
    if raw_rows != total:
        raise ValueError("Tổng số dòng truy vết lệch số dòng Parquet")
    content = buffer.getvalue().encode("utf-8-sig")
    output = DATA / "interim" / RUN / "pairs.csv"
    save_checked(output, content)
    manifest = {
        "id": RUN, "sources": snapshots, "raw_rows": raw_rows, "unique_pairs": len(pairs),
        "duplicate_rows": raw_rows - len(pairs), "shared_unique_pairs": len(set.intersection(*key_sets)),
        "empty_normalized_side_pairs": sum(not tay or not viet for tay, viet in pairs),
        "output": str(output.relative_to(DATA)), "output_sha256": hashlib.sha256(content).hexdigest(),
        "row_number_base": 1, "training_approved": False,
    }
    save_checked(DATA / "manifests" / (RUN + ".json"),
                 (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode())
    jsonl_manifest = {"input_manifest": RUN + ".json", "source_splits": exports,
                      "deduplicated": save_jsonl("pairs.jsonl", merged)}
    save_checked(DATA / "manifests" / (RUN + "-jsonl.json"),
                 (json.dumps(jsonl_manifest, ensure_ascii=False, indent=2) + "\n").encode())
    print(f"{total} dòng nguồn → {len(pairs)} cặp. {output}")


if __name__ == "__main__":
    main()
