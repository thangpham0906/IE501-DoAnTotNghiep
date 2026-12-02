"""Kiểm thử tùy chọn với Whisper và một WAV tiếng Việt cục bộ."""

import os
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.web_app.core.config import WebSettings
from src.web_app.main import create_app


def test_local_whisper_api():
    if os.getenv("ASR_ENGINE_TYPE") != "whisper":
        pytest.skip("Cần đặt ASR_ENGINE_TYPE=whisper để thử ASR thật.")
    wav = Path(os.environ["ASR_TEST_WAV"])
    settings = WebSettings()
    with TestClient(create_app(settings)) as client:
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            health = client.get("/api/health").json()["asr"]
            if health["state"] != "loading":
                break
            time.sleep(0.1)
        assert health["state"] == "ready"
        assert health["is_mock"] is False
        with wav.open("rb") as sample:
            response = client.post("/api/asr/transcribe", files={"file": (wav.name, sample, "audio/wav")})
        assert response.status_code == 200, response.text
        result = response.json()
        assert result["language"] == "vi"
        assert result["transcript"].strip()
        assert result["model_metadata"]["is_mock"] is False
        assert result["model_metadata"]["model_version"] == settings.WHISPER_MODEL_SHA256.lower()
