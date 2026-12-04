"""Rà 7 nguồn của snapshot ban đầu và đối chiếu từng dòng với các tập HF v1."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from .clean_dedup import approved_numbers
from .common import ROOT, describe, ensure_new, read_jsonl, sha256, text_pair, write_json
from .split_dataset import _text_signatures, is_near_duplicate
from .split_hf_candidates import DATA, NAMES, SNAPSHOT, side_key

SOURCES = ("glosbe", "scripture", "textbook", "jw", "local_news", "folk_songs", "dictionary")
PAPER = "https://jst.tnu.edu.vn/jst/article/download/837/pdf"
# Các nghĩa được ghi trực tiếp trong nghiên cứu của Đinh Thị Liên và cộng sự, tr. 198.
GLOSSES = {("nặm", "nước"), ("phja", "núi"), ("đin", "đất"), ("mạ", "ngựa"),
           ("nộc", "chim"), ("mẻ", "mẹ")}


def pair_key(row):
    return tuple(side_key(text.casefold()) for text in text_pair(row))


def checked_rows(path, receipt):
    if sha256(path) != receipt["sha256"]:
        raise ValueError(f"Checksum sai: {path}")
    rows = read_jsonl(path)
    if len(rows) != receipt.get("rows", receipt.get("records")):
        raise ValueError(f"Số dòng sai: {path}")
    return rows


def compare_side(queries, reference):
    """Trả về chỉ số dòng HF trùng và gần trùng trực tiếp ở một phía."""
    signatures = [_text_signatures(text) for text in reference]
    exact = defaultdict(set)
    postings = [defaultdict(list), defaultdict(list)]
    for i, (text, words, grams) in enumerate(signatures):
        exact[side_key(text)].add(i)
        for index, features, minimum in ((0, words, 3), (1, grams, 4)):
            if len(features) >= minimum:
                for token in features:
                    postings[index][token].append(i)

    result = {}
    for text in set(queries):
        sig = _text_signatures(text)
        matches = exact[side_key(sig[0])]
        candidates = set()
        for index, features, minimum in ((0, sig[1], 3), (1, sig[2], 4)):
            if len(features) < minimum:
                continue
            hits = Counter(i for token in features for i in postings[index][token])
            for i, shared in hits.items():
                # Cận dưới chung cho hai phép so Dice và độ bao phủ.
                if 100 * shared >= 85 * min(len(features), len(signatures[i][index + 1])):
                    candidates.add(i)
        near = {i for i in candidates - matches if is_near_duplicate(sig, signatures[i])}
        result[text] = (matches, near)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DATA / "manifests" / "review-legacy-421-v1")
    dest = parser.parse_args().output_dir
    ensure_new(dest)
    registry_path = DATA / "manifests/source_registry.json"
    registry = {r["source_id"]: r for r in json.loads(registry_path.read_text())["sources"]}
    splits = DATA / "interim" / SNAPSHOT / "splits-v1"
    split_receipt = splits / "manifest.json"
    receipt = json.loads(split_receipt.read_text())
    paths = [registry_path, split_receipt]
    legacy = []
    for source in SOURCES:
        entry = registry[source]
        path = ROOT / entry["path"]
        paths.append(path)
        rows = checked_rows(path, entry)
        if approved_numbers(entry, len(rows)):
            raise ValueError("Hồ sơ duyệt đã thay đổi. Cần chạy pipeline nhập dữ liệu đã duyệt.")
        for number, row in enumerate(rows, 1):
            legacy.append((source, number, row))

    references = []
    addresses = []
    for split in NAMES:
        entry = receipt["outputs"][split]
        path = splits / entry["file"]
        paths.append(path)
        rows = checked_rows(path, entry)
        references.extend(rows)
        addresses.extend((split, number) for number in range(1, len(rows) + 1))

    comparisons = [compare_side([r[field] for _, _, r in legacy], [r[field] for r in references])
                   for field in ("tay_text", "vi_text")]
    first = {}
    details = []
    summary = Counter()
    per_source = defaultdict(Counter)
    for source, number, row in legacy:
        key = pair_key(row)
        local_id = f"{source}:{number}"
        original = first.setdefault(key, local_id)
        tay, vi = text_pair(row)
        tay_hits, tay_near = comparisons[0][row["tay_text"]]
        vi_hits, vi_near = comparisons[1][row["vi_text"]]
        same = tay_hits & vi_hits
        entry = registry[source]
        flags = {
            "repeat_in_legacy": original != local_id,
            "exact_pair_in_hf": bool(same),
            "either_side_in_hf": bool(tay_hits or vi_hits),
            "near_side_in_hf": bool(tay_near or vi_near),
            "identical_sides": key[0] == key[1],
            "literal_list_match": number in entry.get("literal_list_check", {}).get("matched_record_numbers", []),
            "meaning_corroborated": key in GLOSSES,
        }
        for counts in (summary, per_source[source]):
            counts["rows"] += 1
            counts.update({k: int(v) for k, v in flags.items()})
        details.append({
            "source": source, "record_number": number, "source_doc_id": row["source_doc_id"],
            "tay_text": tay, "vi_text": vi, "status": "pending_evidence",
            "first_legacy_occurrence": original, **flags,
            "exact_hf_records": " ".join(f"{addresses[i][0]}:{addresses[i][1]}" for i in sorted(same)),
            "hf_splits_matching_either_side": " ".join(sorted({addresses[i][0] for i in tay_hits | vi_hits})),
            "hf_splits_near_either_side": " ".join(sorted({addresses[i][0] for i in tay_near | vi_near})),
            "meaning_reference": PAPER if key in GLOSSES else "",
            "source_url": row.get("source_url", ""), "origin": entry["content_origin_status"],
            "permission": entry["usage_permission_status"], "language_review": entry["language_review_status"],
            "translation_review": entry["translation_review_status"],
        })

    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "review"
        stage.mkdir()
        table = stage / "records.csv"
        with table.open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=details[0].keys())
            writer.writeheader()
            writer.writerows(details)
        write_json(stage / "manifest.json", {
            "stage": "review_legacy_pairs", "code": describe(Path(__file__)),
            "inputs": [describe(p) for p in paths], "summary": dict(summary), "per_source": dict(per_source),
            "unique_legacy_pairs": len(first),
            "unique_pairs_already_in_hf": len({pair_key(r) for _, _, r in legacy} & {pair_key(r) for r in references}),
            "reviewed_rows": len(details), "training_eligible": 0, "added_pairs": 0,
            "output": {"file": table.name, "sha256": sha256(table)},
        })
        stage.rename(dest)
    print(dict(summary), len(first), len(references))


if __name__ == "__main__":
    main()
