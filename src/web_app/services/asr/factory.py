"""Factory tạo ASR Engine theo cấu hình WebSettings."""

from src.web_app.core.config import WebSettings
from src.web_app.services.asr.base import ASREngine
from src.web_app.services.asr.mock import MockASREngine
from src.web_app.services.asr.whisper_engine import WhisperASREngine


def create_asr_engine(settings: WebSettings) -> ASREngine | None:
    """Tạo ASR Engine dựa trên cấu hình WebSettings.

    Factory không thực hiện load() blocking. Trả về None nếu ASR_ENGINE_TYPE="disabled".
    """
    if settings.ASR_ENGINE_TYPE == "disabled":
        return None
    if settings.ASR_ENGINE_TYPE == "mock":
        return MockASREngine(mock_delay_ms=settings.MOCK_DELAY_MS)
    if settings.ASR_ENGINE_TYPE == "whisper":
        return WhisperASREngine(settings.ASR_DEVICE, settings.WHISPER_MODEL_SHA256)
    raise ValueError(f"Không hỗ trợ ASR_ENGINE_TYPE: {settings.ASR_ENGINE_TYPE}")
