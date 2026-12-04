"""Gộp hai mục từ ở trang 198 của bài TNU 837 vào bộ ứng viên HF v1."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .common import describe, ensure_new, read_jsonl, sha256, text_pair, write_json, write_jsonl
from .split_hf_candidates import DATA, NAMES, SNAPSHOT, audit_files, group_rows, side_key

ARTICLE = "https://jst.tnu.edu.vn/jst/article/view/837"
PDF = "https://jst.tnu.edu.vn/jst/article/download/837/pdf"
SOURCE = "TNU-JST-837"
GLOSSES = [("phja", "núi"), ("mẻ", "mẹ")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DATA / "interim" / "vitay-candidates-v2")
    dest = parser.parse_args().output_dir
    ensure_new(dest)
    base = DATA / "interim" / SNAPSHOT / "splits-v1"
    receipt = base / "manifest.json"
    parent = json.loads(receipt.read_text())
    rows = []
    locations = []
    for name in NAMES:
        entry = parent["outputs"][name]
        path = base / entry["file"]
        if sha256(path) != entry["sha256"]:
            raise ValueError(f"Checksum đầu vào sai: {path}")
        part = read_jsonl(path)
        rows.extend(part)
        locations.extend((name, i) for i in range(1, len(part) + 1))

    original_size = len(rows)
    for row in rows:
        if tuple(side_key(t.casefold()) for t in text_pair(row)) in GLOSSES:
            raise ValueError("Cặp từ đã có trong bản đầu vào")
    for tay, vi in GLOSSES:
        rows.append({"tay_text": tay, "vi_text": vi, "sources": [SOURCE],
                     "source_documents": [ARTICLE], "source_url": PDF, "source_page": 198,
                     "alignment_level": "word_aligned", "creation_method": "transcribed_published_gloss",
                     "training_approved": False})

    # Cả hai mục từ lấy từ cùng bài, nên đưa toàn bộ hai nhóm liên thông vào train.
    to_train = set()
    for group in group_rows(rows):
        if any(i >= original_size for i in group):
            to_train.update(group)
    result = {name: [] for name in NAMES}
    moved = []
    for i, row in enumerate(rows):
        old, number = locations[i] if i < original_size else (None, None)
        target = "train" if i in to_train else old
        if old == "test" and target != old:
            raise ValueError("Nhóm từ mới chạm tập test của bản v1")
        if old and old != target:
            moved.append({"from": old, "row": number, "to": target, **row})
        result[target].append(row)

    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "dataset"
        outputs = {}
        for name, part in (("pairs", rows), *result.items()):
            path = stage / f"{name}.jsonl"
            write_jsonl(path, part)
            outputs[name] = {"file": path.name, "rows": len(part), "sha256": sha256(path)}
        checks = audit_files(stage, read_jsonl(stage / "pairs.jsonl"))
        write_json(stage / "manifest.json", {
            "version": "vitay-candidates-v2", "status": "candidate_split", "training_approved": False,
            "base_manifest": describe(receipt), "outputs": outputs, "verification": checks,
            "document_grouping": {"source": SOURCE, "split": "train", "pairs": GLOSSES},
            "moved_base_rows": moved, "new_records": len(GLOSSES), "source": {
                "id": SOURCE, "title": "Hệ thống biểu tượng trong Then Tày",
                "authors": ["Đinh Thị Liên", "Nguyễn Thị Ngọc Anh"], "year": 2017,
                "journal": "Tạp chí Khoa học và Công nghệ, Đại học Thái Nguyên",
                "volume_issue": "174(14)", "pages": "197–202", "cited_page": 198,
                "article": ARTICLE, "pdf": PDF,
                "pdf_sha256": "add3ac4354d160d67814520adee52e7ea0b670ee1bf2020215a4d173cc918f7d",
                "publisher_policy": "https://jst.tnu.edu.vn/jst/about/submissions",
                "publisher_article_license": "CC BY-NC-ND 4.0",
            }})
        stage.rename(dest)


if __name__ == "__main__":
    main()
