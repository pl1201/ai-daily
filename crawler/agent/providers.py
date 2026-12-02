"""Provider cho agent: interface nhỏ, chọn bằng biến môi trường AGENT_PROVIDER (none | ollama).

GitHub Models đã ngừng (docs/decisions/ADR-0002); provider cloud khác chỉ thêm sau khi kiểm tra điều khoản.
"""

from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from pathlib import Path

import httpx

SCHEMA_PATH = Path(__file__).resolve().parent.parent.parent / "schema" / "agent_output.json"


class ProviderError(Exception):
    """Gọi mô hình thất bại. Agent bắt lỗi này và dùng tóm tắt mặc định."""


class Provider(ABC):
    name: str
    model: str | None = None

    @abstractmethod
    def complete(self, prompt: str) -> str:
        """Trả văn bản đầu ra (kỳ vọng là JSON). Ném ProviderError nếu hỏng."""


class NoneProvider(Provider):
    name = "none"

    def complete(self, prompt: str) -> str:  # pragma: no cover - không bao giờ được gọi
        raise ProviderError("AGENT_PROVIDER=none")


class OllamaProvider(Provider):
    """Ollama chạy local (không tốn tiền). Dùng `format` = JSON schema để mô hình bị ràng buộc đầu ra.

    API đã đối chiếu với tài liệu chính thức (docs/sources.md): POST /api/generate với `model`, `prompt`,
    `format` (`json` hoặc JSON schema), `stream: false`, `options`; kết quả ở trường `response`.
    """

    name = "ollama"

    def __init__(
        self, host: str, model: str, timeout_s: float = 300.0, client: httpx.Client | None = None
    ):
        if not model:
            raise ProviderError("Thiếu OLLAMA_MODEL (tên model đã `ollama pull`)")
        self.host, self.model = host.rstrip("/"), model
        self.client = client or httpx.Client(timeout=timeout_s)

    def complete(self, prompt: str) -> str:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        last_error = "không rõ"
        for fmt in (
            schema,
            "json",
        ):  # schema trước; Ollama cũ không hiểu schema thì lùi về JSON mode
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": fmt,
                "options": {"temperature": 0.2},
            }
            try:
                resp = self.client.post(f"{self.host}/api/generate", json=payload)
            except httpx.HTTPError as exc:
                raise ProviderError(f"Không gọi được Ollama: {type(exc).__name__}") from exc
            if resp.status_code == 400 and fmt is schema:
                last_error = f"HTTP 400 với schema: {resp.text[:120]}"
                continue
            if resp.status_code != 200:
                raise ProviderError(f"Ollama trả HTTP {resp.status_code}: {resp.text[:120]}")
            try:
                text = resp.json()["response"]
            except (ValueError, KeyError) as exc:
                raise ProviderError("Phản hồi Ollama không có trường 'response'") from exc
            if not isinstance(text, str) or not text.strip():
                raise ProviderError("Ollama trả về văn bản rỗng")
            return text
        raise ProviderError(last_error)


def make_provider(env: dict[str, str] | None = None) -> Provider:
    env = dict(os.environ if env is None else env)
    name = (env.get("AGENT_PROVIDER") or "none").strip().lower()
    if name == "none":
        return NoneProvider()
    if name == "ollama":
        return OllamaProvider(
            env.get("OLLAMA_HOST", "http://localhost:11434"), env.get("OLLAMA_MODEL", "")
        )
    raise ProviderError(f"AGENT_PROVIDER không hợp lệ: {name!r} (chỉ hỗ trợ none, ollama)")
