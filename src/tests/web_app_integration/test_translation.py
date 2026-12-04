"""Kiểm tra giao tiếp của cả hai chiều dịch khi bật bundle thật."""

import time

import pytest
from fastapi.testclient import TestClient

from src.web_app.core.config import WebSettings
from src.web_app.main import create_app


def test_local_translation_bundle():
    settings = WebSettings()
    if settings.TRANSLATION_ENGINE_TYPE != "pipeline":
        pytest.skip("Chưa chọn engine dịch pipeline.")
    with TestClient(create_app(settings)) as client:
        # Lần khởi động đầu có thể cần tải toàn bộ bản phát hành E0.
        deadline = time.monotonic() + 600
        while True:
            health = client.get("/api/health").json()["translation"]
            if health["state"] != "loading" or time.monotonic() >= deadline:
                break
            time.sleep(0.1)

        assert health["state"] == "ready", f"Bundle dịch chưa sẵn sàng: {health}"
        assert health["engine_type"] == "pipeline" and health["is_mock"] is False
        assert set(health["supported_directions"]) == {"vi-tay", "tay-vi"}
        model_id = health["active_model_id"]
        models = client.get("/api/models").json()["models"]
        assert any(m["id"] == model_id and m["is_mock"] is False for m in models)

        expected = {"victorpham0906/ViTay-translation", "mavietduc/ViTay-translation"}
        assert {entry["id"] for entry in models} == expected
        assert [entry["id"] for entry in models if entry["is_default"]] == [model_id]
        for entry in models:
            for direction, text in (("vi-tay", "chào bạn"), ("tay-vi", "Tuộng mầư.")):
                response = client.post("/api/translate", json={
                    "text": text, "direction": direction, "model_id": entry["id"],
                })
                assert response.status_code == 200, response.text
                result = response.json()
                assert result["model_metadata"]["model_id"] == entry["id"]
                assert result["model_metadata"]["checkpoint_version"] == entry["bundle_version"]
                assert result["direction"] == direction
                assert result["translation"].strip()
                if entry["id"] == "mavietduc/ViTay-translation" and text == "chào bạn":
                    # Hồi quy giải mã trên checkpoint đã ghim, chưa phải nhãn dịch do người duyệt.
                    assert result["translation"] == "tuộng mầư"

        text = "Hôm nay trời đẹp."
        for direction, source, target in (("vi-tay", "vi", "tyz"), ("tay-vi", "tyz", "vi")):
            response = client.post("/api/translate", json={
                "text": text, "direction": direction, "model_id": model_id,
            })
            assert response.status_code == 200, response.text
            result = response.json()
            assert (result["direction"], result["source_lang"], result["target_lang"]) == (
                direction, source, target,
            )
            meta = result["model_metadata"]
            assert meta["is_mock"] is False and meta["model_id"] == model_id
            assert all(meta[k] for k in ("artifact_id", "checkpoint_version", "tokenizer_version"))
            text = result["translation"].strip()
            assert text and not text.startswith("[MOCK")
