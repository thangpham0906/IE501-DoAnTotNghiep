"""Adapter phục vụ bản ViTày đã phát hành trên Hugging Face."""

import hashlib
import json
import logging
from pathlib import Path
import subprocess

from src.web_app.core.config import REPO_ROOT
from src.web_app.core.exceptions import (
    InferenceFailedError, InputTooLongError, ModelNotReadyError, UnsupportedDirectionError,
)
from src.web_app.core.language import DIRECTION_LANG_MAP
from src.web_app.services.translation.base import BundleModelInfo, TranslationMetadata, TranslationResult


class ViTayTranslationEngine:
    def __init__(self, device: str, *, mavietduc: bool = False) -> None:
        self.device = device
        self.model = None
        self.tokenizer = None
        self.mavietduc = mavietduc
        manifest_name = "mavietduc_vitay.json" if mavietduc else "vitay_e0.json"
        self.manifest = json.loads((REPO_ROOT / "configs" / manifest_name).read_text(encoding="utf-8"))

    def _missing_files(self, root: Path) -> list[str]:
        missing = []
        for name, expected in self.manifest["sha256"].items():
            path = root / name
            if not path.exists():
                missing.append(name)
                continue
            with path.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                    raise ModelNotReadyError(f"Checksum ViTày sai ở {name}.")
        return missing

    def _ensure_bundle(self, root: Path) -> None:
        missing = self._missing_files(root)
        if not missing:
            return
        logging.getLogger(__name__).info("Thiếu %s. Đang tải ViTày vào %s.", ", ".join(missing), root)
        try:
            subprocess.run(
                ["hf", "download", self.manifest["model_id"], "--revision", self.manifest["revision"],
                 "--local-dir", str(root)],
                check=True,
            )
        except FileNotFoundError as exc:
            raise ModelNotReadyError("Thiếu lệnh hf. Hãy kích hoạt môi trường đã cài requirements-web-ml.txt.") from exc
        except subprocess.CalledProcessError as exc:
            raise ModelNotReadyError(f"hf download thất bại (mã {exc.returncode}). Xem log máy chủ.") from exc
        missing = self._missing_files(root)
        if missing:
            raise ModelNotReadyError(f"Tải ViTày chưa đủ tệp: {', '.join(missing)}.")

    def load(self, bundle_path: str | Path | None = None) -> None:
        if not bundle_path:
            raise ModelNotReadyError("Thiếu đường dẫn bộ tệp ViTày.")
        root = Path(bundle_path)
        self._ensure_bundle(root)
        import sentencepiece
        import torch
        from src.models.vitay_e0 import ModelConfig, Seq2SeqTransformer

        config = ModelConfig(**json.loads((root / "config.json").read_text(encoding="utf-8")))
        tokenizer = sentencepiece.SentencePieceProcessor(model_file=str(root / "spm.model"))
        model = Seq2SeqTransformer(config)
        state = torch.load(root / self.manifest["weights"], map_location="cpu", weights_only=True)
        model.load_state_dict(state, strict=True)
        self.model = model.to(self.device).eval()
        self.tokenizer = tokenizer

    def is_ready(self) -> bool:
        return self.model is not None and self.tokenizer is not None

    def get_supported_directions(self) -> list[str]:
        return list(DIRECTION_LANG_MAP) if self.is_ready() else []

    def get_metadata(self) -> TranslationMetadata:
        return TranslationMetadata(
            model_id=self.manifest["model_id"], artifact_id=self.manifest["weights"],
            checkpoint_version=self.manifest["revision"], tokenizer_version=self.manifest["sha256"]["spm.model"],
            engine_type="pipeline", is_mock=False,
        )

    def get_bundle_info(self) -> BundleModelInfo | None:
        if not self.is_ready():
            return None
        return BundleModelInfo(
            id=self.manifest["model_id"], name=self.manifest["name"],
            bundle_version=self.manifest["revision"], engine_type="pipeline", is_mock=False,
            supported_directions=self.get_supported_directions(),
        )

    def translate(self, text: str, direction: str) -> TranslationResult:
        if not self.is_ready():
            raise ModelNotReadyError()
        if direction not in DIRECTION_LANG_MAP:
            raise UnsupportedDirectionError()
        source, target = DIRECTION_LANG_MAP[direction]
        result = self.model.translate(self.tokenizer, text, source, target, mavietduc=self.mavietduc)
        if result is None:
            raise InputTooLongError("Số token đầu vào vượt giới hạn vị trí của ViTày.")
        if not result:
            raise InferenceFailedError("ViTày trả về bản dịch rỗng.")
        return TranslationResult(result, direction, source, target, self.get_metadata())

    def unload(self) -> None:
        self.model = None
        self.tokenizer = None
