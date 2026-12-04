"""Chia snapshot ứng viên HF 80/10/10, bảo toàn nguồn và trạng thái duyệt."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unicodedata

from .common import ROOT, describe, ensure_new, read_jsonl, sha256, write_json, write_jsonl
from .split_dataset import _text_signatures

SNAPSHOT = "hf-tay-vi-6797450-45da252-v1"
DATA = ROOT / "data"
NAMES = ("train", "validation", "test")


def side_key(text):
    # Gộp cả biến thể dấu câu bên trong nhưng vẫn giữ dấu chữ/giọng.
    return " ".join("".join(
        " " if unicodedata.category(ch).startswith("P") else ch for ch in text
    ).split()) or text


def similar_groups(features, *, words):
    """Sinh liên kết đủ để giữ mọi cặp đạt quy tắc 0,85 của split_dataset cùng tập."""
    minimum = 3 if words else 4
    unique = {}
    for index, tokens in enumerate(features):
        if len(tokens) < minimum:
            continue
        key = frozenset(tokens)
        if key in unique:
            yield index, unique[key]
        else:
            unique[key] = index

    ordered = sorted(unique, key=len, reverse=True)
    frequency = Counter(token for feature in ordered for token in feature)
    postings = defaultdict(list)
    left = 0
    for position, tokens in enumerate(ordered):
        size = len(tokens)
        # Với a <= b, containment cần b <= 2a. Dice >= 0,85 cần 85b <= 115a.
        maximum = 2 * size if words else 115 * size // 85
        while len(ordered[left]) > maximum:
            left += 1

        # Mọi kết quả phải có ít nhất ceil(0,85*a) phần tử chung. Vì thế
        # ít nhất một phần tử trong prefix này phải xuất hiện ở cả hai tập.
        prefix_size = size - (85 * size + 99) // 100 + 1
        candidates = set()
        for token in sorted(tokens, key=frequency.__getitem__)[:prefix_size]:
            posting = postings[token]
            candidates.update(posting[bisect_left(posting, left):])
        for other in candidates:
            prior = ordered[other]
            shared = len(tokens & prior)
            if words:
                matches = 100 * shared >= 85 * size
            else:
                matches = 200 * shared >= 85 * (size + len(prior))
            if matches:
                yield unique[tokens], unique[prior]
        for token in tokens:
            postings[token].append(position)


def group_rows(rows):
    parent = list(range(len(rows)))

    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(i, j):
        parent[root(i)] = root(j)

    for field in ("tay_text", "vi_text"):
        first = {}
        signatures = [_text_signatures(row[field]) for row in rows]
        for i, (norm, _, _) in enumerate(signatures):
            key = side_key(norm)
            join(i, first.setdefault(key, i))
        for index, words in ((1, True), (2, False)):
            for i, j in similar_groups((sig[index] for sig in signatures), words=words):
                join(i, j)
    grouped = defaultdict(list)
    for i in range(len(rows)):
        grouped[root(i)].append(i)
    return list(grouped.values())


def partition(groups, total, seed):
    rng = random.Random(seed)
    rng.shuffle(groups)
    targets = [total * 8 // 10, round(total / 10)]
    targets.append(total - sum(targets))
    splits = [[] for _ in targets]
    for group in sorted(groups, key=len, reverse=True):
        fits = [i for i in range(3) if len(splits[i]) + len(group) <= targets[i]]
        chosen = min(fits or range(3), key=lambda i: len(splits[i]) / targets[i])
        splits[chosen].extend(group)
    return dict(zip(NAMES, splits))


def audit_files(stage, rows):
    """Đọc lại JSONL và kiểm tra chéo bằng chỉ mục đầy đủ, độc lập với prefix."""
    files = {name: read_jsonl(stage / f"{name}.jsonl") for name in NAMES}
    by_pair = {(r["tay_text"], r["vi_text"]): r for r in rows}
    for part in files.values():
        for record in part:
            if by_pair.pop((record["tay_text"], record["vi_text"]), None) != record:
                raise ValueError("Bản ghi thừa, trùng hoặc sai thông tin nguồn")
    if by_pair:
        raise ValueError("Thiếu bản ghi sau khi chia")

    for field in ("tay_text", "vi_text"):
        signatures = {name: [_text_signatures(r[field]) for r in part]
                      for name, part in files.items()}
        for right_index, name in enumerate(NAMES[1:], 1):
            right = signatures[name]
            left = [s for prior in NAMES[:right_index] for s in signatures[prior]]
            if {side_key(s[0]) for s in right} & {side_key(s[0]) for s in left}:
                raise ValueError(f"Trùng {field} trong {name}")
            for column, minimum in ((1, 3), (2, 4)):
                postings = defaultdict(list)
                for i, sig in enumerate(right):
                    if len(sig[column]) >= minimum:
                        for token in sig[column]:
                            postings[token].append(i)
                for sig in left:
                    tokens = sig[column]
                    if len(tokens) < minimum:
                        continue
                    counts = Counter(i for token in tokens for i in postings[token])
                    for i, shared in counts.items():
                        a, b = len(tokens), len(right[i][column])
                        if column == 1:
                            near = min(a, b) * 2 >= max(a, b) and shared / min(a, b) >= 0.85
                        else:
                            near = 2 * shared / (a + b) >= 0.85
                        if near:
                            raise ValueError(f"Gần trùng {field} trong {name}")
    return {"all_input_records_preserved_once": True, "exact_cross_split": 0,
            "near_cross_split_at_0.85": 0, "sides_checked": ["tay_text", "vi_text"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DATA / "interim" / SNAPSHOT / "splits-v1")
    args = parser.parse_args()
    dest = args.output_dir
    ensure_new(dest)
    receipt = DATA / "manifests" / f"{SNAPSHOT}-jsonl.json"
    entry = json.loads(receipt.read_text())["deduplicated"]
    source = DATA / entry["path"]
    if sha256(source) != entry["sha256"]:
        raise ValueError("Checksum snapshot sai")
    rows = read_jsonl(source)
    if len(rows) != entry["rows"] or any(row["training_approved"] is not False for row in rows):
        raise ValueError("Đầu vào khác snapshot ứng viên")

    groups = group_rows(rows)
    splits = partition(groups, len(rows), seed=42)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "splits"
        info = {}
        for name, indices in splits.items():
            path = stage / f"{name}.jsonl"
            write_jsonl(path, [rows[i] for i in sorted(indices)])
            info[name] = {"rows": len(indices), "file": path.name, "sha256": sha256(path)}
        write_json(stage / "manifest.json", {
            "snapshot": SNAPSHOT, "input": describe(source), "input_rows": len(rows),
            "status": "candidate_split", "training_approved": False, "seed": 42,
            "target_percent": [80, 10, 10], "outputs": info, "groups": len(groups),
            "largest_group": max(map(len, groups)),
            "grouping": "Either side: NFC/casefold/whitespace/punctuation, or word containment or character trigram Dice at 0.85 (split_dataset defaults).",
            "verification": audit_files(stage, rows),
            "source_documents": "unavailable; source_rows identify records, not documents",
        })
        stage.rename(dest)
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
