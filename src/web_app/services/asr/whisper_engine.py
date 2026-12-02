"""Nhận dạng tiếng Việt bằng weights Whisper đa ngôn ngữ cục bộ."""

import hashlib
from pathlib import Path

from src.web_app.core.exceptions import (
    ModelNotReadyError,
    NoSpeechDetectedError,
    UnsupportedASRLanguageError,
)
from src.web_app.services.asr.base import ASRMetadata, ASRResult, AudioInput


class WhisperASREngine:
    def __init__(self, device: str, expected_sha256: str | None) -> None:
        self.device = device
        self.expected_sha256 = expected_sha256
        self._model = None
        self._metadata = ASRMetadata("whisper", "unloaded", "whisper", False)

    def load(self, model_path: str | Path | None = None) -> None:
        self.unload()
        path = Path(model_path).resolve() if model_path else None
        if not path or not path.is_file() or not self.expected_sha256:
            raise ModelNotReadyError("Whisper cần file weights cục bộ và SHA-256.")
        with path.open("rb") as weights:
            digest = hashlib.file_digest(weights, "sha256").hexdigest()
        if digest != self.expected_sha256.lower():
            raise ModelNotReadyError("Checksum weights Whisper không khớp.")

        import whisper

        model = whisper.load_model(str(path), device=self.device)
        if not model.is_multilingual:
            raise ModelNotReadyError("Tiếng Việt cần checkpoint Whisper đa ngôn ngữ.")
        self._metadata = ASRMetadata(path.stem, digest, "whisper", False)
        self._model = model

    def is_ready(self) -> bool:
        return self._model is not None

    def get_metadata(self) -> ASRMetadata:
        return self._metadata

    def transcribe(self, audio: AudioInput, language: str = "vi") -> ASRResult:
        if self._model is None:
            raise ModelNotReadyError()
        if language != "vi":
            raise UnsupportedASRLanguageError()

        import numpy as np

        waveform = np.frombuffer(audio.pcm_bytes, dtype="<i2").astype(np.float32) / 32768.0
        result = self._model.transcribe(
            waveform, language=language, task="transcribe", fp16=self.device == "cuda",
            temperature=0.0, verbose=None,
        )
        transcript = result["text"].strip()
        if not transcript:
            raise NoSpeechDetectedError()
        return ASRResult(transcript, language, audio.duration_sec, self._metadata)

    def unload(self) -> None:
        self._model = None
        self._metadata = ASRMetadata("whisper", "unloaded", "whisper", False)
