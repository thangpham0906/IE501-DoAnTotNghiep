"""Chạy lại khảo sát ASR qua API trên WAV và transcript của manifest FLEURS."""

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import httpx


def tokens(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).lower())


def edit_distance(reference: list[str], transcript: list[str]) -> int:
    previous = list(range(len(transcript) + 1))
    for i, word in enumerate(reference, start=1):
        current = [i]
        for j, predicted in enumerate(transcript, start=1):
            current.append(min(
                previous[j] + 1,
                current[j - 1] + 1,
                previous[j - 1] + int(word != predicted),
            ))
        previous = current
    return previous[-1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--manifest", type=Path, default=Path("docs/asr/fleurs-vi-tiny.json"))
    parser.add_argument("--wav-dir", type=Path, default=Path("data/interim/asr-fleurs-vi/pcm"))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    rows = []
    total_edits = total_tokens = 0
    with httpx.Client(base_url=args.url, timeout=60, trust_env=False) as client:
        for sample in manifest["samples"]:
            filename = sample["file"]
            wav = (args.wav_dir / filename).read_bytes()
            if hashlib.sha256(wav).hexdigest() != sample["pcm_wav_sha256"]:
                raise ValueError(f"SHA-256 WAV không khớp: {filename}")
            response = client.post("/api/asr/transcribe", files={"file": (filename, wav, "audio/wav")})
            response.raise_for_status()
            result = response.json()
            model = result["model_metadata"]
            if model["is_mock"] or model["model_version"] != manifest["sha256"] or result["language"] != "vi":
                raise ValueError("Kết quả ASR không khớp engine hoặc ngôn ngữ trong manifest.")
            reference = tokens(sample["reference"])
            edits = edit_distance(reference, tokens(result["transcript"]))
            rows.append({"file": filename, "transcript": result["transcript"],
                         "reference_tokens": len(reference), "edits": edits})
            total_edits += edits
            total_tokens += len(reference)
    if not total_tokens:
        raise ValueError("Manifest thiếu token tham chiếu.")
    print(json.dumps({"samples": rows, "edits": total_edits, "tokens": total_tokens,
                      "wer": total_edits / total_tokens}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
