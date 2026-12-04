"""Kiến trúc suy luận của checkpoint ViTày E0, từ project IE400 (951988a)."""

from __future__ import annotations

from dataclasses import dataclass
import re

import torch
import torch.nn as nn
import torch.nn.functional as F


PAD, BOS, EOS, UNK = 0, 1, 2, 3
LANG2ID = {"vi": 0, "ty": 1, "tyz": 1}


def _has_repeated_pair(words: list[str]) -> bool:
    pairs = list(zip(words, words[1:]))
    return len(set(pairs)) < len(pairs)


@dataclass
class ModelConfig:
    vocab_size: int
    d_model: int = 384
    num_heads: int = 6
    d_ff: int = 1536
    num_encoder_layers: int = 6
    num_decoder_layers: int = 6
    max_pos: int = 1024
    emb_dropout: float = 0.1
    attn_pdrop: float = 0.1
    resid_pdrop: float = 0.1
    layerdrop: float = 0.1
    pad_token_id: int = 0
    tie_embeddings: bool = True
    num_langs: int = 2


class PositionalEmbedding(nn.Module):
    def __init__(self, max_pos: int, d_model: int) -> None:
        super().__init__()
        self.weight = nn.Embedding(max_pos, d_model)

    def forward(self, positions: torch.Tensor) -> torch.Tensor:
        return self.weight(positions)


class Seq2SeqTransformer(nn.Module):
    def __init__(self, cfg: ModelConfig) -> None:
        super().__init__()
        self.cfg = cfg
        self.token_emb = nn.Embedding(cfg.vocab_size, cfg.d_model, padding_idx=cfg.pad_token_id)
        self.lang_emb = nn.Embedding(cfg.num_langs, cfg.d_model)
        self.pos_emb = PositionalEmbedding(cfg.max_pos, cfg.d_model)
        self.emb_drop = nn.Dropout(cfg.emb_dropout)
        # Giữ tên module `enc_layer`/`dec_layer` như checkpoint gốc; tác giả đã
        # đăng ký cả layer mẫu lẫn các bản sao trong encoder/decoder state-dict.
        self.enc_layer = nn.TransformerEncoderLayer(
            d_model=cfg.d_model,
            nhead=cfg.num_heads,
            dim_feedforward=cfg.d_ff,
            dropout=cfg.resid_pdrop,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(self.enc_layer, num_layers=cfg.num_encoder_layers)
        self.dec_layer = nn.TransformerDecoderLayer(
            d_model=cfg.d_model,
            nhead=cfg.num_heads,
            dim_feedforward=cfg.d_ff,
            dropout=cfg.resid_pdrop,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.decoder = nn.TransformerDecoder(self.dec_layer, num_layers=cfg.num_decoder_layers)
        self.ln_enc = nn.RMSNorm(cfg.d_model)
        self.ln_dec = nn.RMSNorm(cfg.d_model)
        self.lm_head = nn.Linear(cfg.d_model, cfg.vocab_size, bias=False)
        if cfg.tie_embeddings:
            self.lm_head.weight = self.token_emb.weight

    def _embed(self, input_ids: torch.Tensor, lang_id: int) -> torch.Tensor:
        batch, length = input_ids.size()
        positions = torch.arange(length, device=input_ids.device).clamp_max(self.cfg.max_pos - 1)
        positions = positions.unsqueeze(0).expand(batch, length)
        languages = torch.full((batch, length), lang_id, device=input_ids.device)
        return self.emb_drop(self.token_emb(input_ids) + self.pos_emb(positions) + self.lang_emb(languages))

    def encode(self, src_ids: torch.Tensor, src_lang_id: int) -> tuple[torch.Tensor, torch.Tensor]:
        padding = src_ids.eq(self.cfg.pad_token_id)
        encoded = self.encoder(self._embed(src_ids, src_lang_id), src_key_padding_mask=padding)
        return self.ln_enc(encoded), padding

    def decode(
        self,
        tgt_ids: torch.Tensor,
        encoded: torch.Tensor,
        src_padding: torch.Tensor,
        tgt_lang_id: int,
    ) -> torch.Tensor:
        length = tgt_ids.size(1)
        causal = torch.triu(torch.ones(length, length, device=tgt_ids.device, dtype=torch.bool), 1)
        decoded = self.decoder(
            self._embed(tgt_ids, tgt_lang_id),
            encoded,
            tgt_mask=causal,
            tgt_key_padding_mask=tgt_ids.eq(self.cfg.pad_token_id),
            memory_key_padding_mask=src_padding,
        )
        return self.ln_dec(decoded)

    @torch.inference_mode()
    def generate(
        self,
        src_ids: torch.Tensor,
        src_lang_id: int,
        tgt_lang_id: int,
        max_len: int = 128,
        bos_id: int = BOS,
        eos_id: int = EOS,
        beam_size: int = 2,
        length_penalty: float = 0.8,
        initial_beams: int = 1,
    ) -> tuple[torch.Tensor, float]:
        if src_ids.size(0) != 1:
            raise ValueError("ViTay generate hiện chỉ hỗ trợ batch_size=1")
        encoded, src_padding = self.encode(src_ids, src_lang_id)
        beams = [
            {"tokens": torch.tensor([bos_id], device=src_ids.device), "logprob": 0.0, "finished": False}
            for _ in range(initial_beams)
        ]

        def rank(beam: dict[str, object]) -> float:
            length = len(beam["tokens"])  # type: ignore[arg-type]
            penalty = ((5 + length) / 6) ** length_penalty
            return float(beam["logprob"]) / penalty

        for _ in range(max_len):
            candidates: list[dict[str, object]] = []
            for beam in beams:
                if beam["finished"]:
                    candidates.append(beam)
                    continue
                target = beam["tokens"].unsqueeze(0)  # type: ignore[union-attr]
                logits = self.lm_head(self.decode(target, encoded, src_padding, tgt_lang_id)[:, -1, :])
                values, indices = torch.topk(F.log_softmax(logits, dim=-1).squeeze(0), beam_size)
                for score, token in zip(values.tolist(), indices.tolist()):
                    tokens = torch.cat([beam["tokens"], torch.tensor([token], device=src_ids.device)])  # type: ignore[list-item]
                    candidates.append(
                        {
                            "tokens": tokens,
                            "logprob": float(beam["logprob"]) + score,
                            "finished": token == eos_id,
                        }
                    )
            beams = sorted(candidates, key=rank, reverse=True)[:beam_size]
            if all(bool(beam["finished"]) for beam in beams):
                break
        best = max(beams, key=rank)
        return best["tokens"], rank(best)  # type: ignore[return-value]

    def translate(self, tokenizer, text: str, source: str, target: str, *, mavietduc: bool = False) -> str | None:
        """Dùng quy ước token nguồn và giải mã của từng bản phát hành."""
        ids = tokenizer.encode(text, out_type=int)
        if not mavietduc:
            ids = [BOS, *ids, EOS]
        if len(ids) > self.cfg.max_pos:
            return None
        if not ids:
            return ''
        tokens = torch.tensor([ids], dtype=torch.long, device=self.token_emb.weight.device)
        # Bản mavietduc khởi tạo bốn beam giống nhau theo model.py của tác giả.
        width = 4 if mavietduc else 2
        generated, _ = self.generate(
            tokens, LANG2ID[source], LANG2ID[target],
            beam_size=width, initial_beams=width if mavietduc else 1,
        )
        special = (PAD, BOS, EOS) if mavietduc else (BOS, EOS)
        result = tokenizer.decode([i for i in generated.tolist() if i not in special]).strip()
        if not mavietduc or source != "vi":
            return result

        # Chỉ thử kết thúc sớm cho câu nguồn ngắn, không chủ ý lặp từ.
        source_words = re.findall(r"\w+", text.casefold())
        words = result.split()
        if not (1 <= len(source_words) <= 4 and len(set(source_words)) == len(source_words)):
            return result
        if not _has_repeated_pair([word.casefold() for word in words]):
            return result

        # So sánh các giả thuyết khác nhau, ưu tiên chuỗi ngắn đã sinh EOS.
        retry, _ = self.generate(tokens, LANG2ID[source], LANG2ID[target], beam_size=width, length_penalty=-2.0)
        if retry[-1].item() != EOS:
            return result
        candidate = tokenizer.decode([i for i in retry.tolist() if i not in special]).strip()
        prefix = candidate.split()
        if not any(char.isalpha() for char in candidate) or prefix != words[:len(prefix)]:
            return result
        tail = words[len(prefix):]
        if not tail or not set(tail).issubset(prefix):
            return result
        return result if _has_repeated_pair([word.casefold() for word in prefix]) else candidate
