"""Zero-dependency HTTP client for a live `bloodtok serve` Tokenizer Service."""

from __future__ import annotations

import json
import urllib.request
from typing import Any, Dict, List, Optional


class BloodTokClient:
    """Thin stdlib-only HTTP/1.1 client for BloodTok (`/v1/encode`, `/v1/decode`, `/v1/count`, `/v1/chunk`, `/v1/truncate`)."""

    def __init__(self, base_url: str = "http://127.0.0.1:8794", timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _req(self, method: str, path: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"Connection": "close"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def health(self) -> Dict[str, Any]:
        return self._req("GET", "/health")

    def stats(self) -> Dict[str, Any]:
        return self._req("GET", "/stats")

    def encode(self, text: str, allow_special: bool = True) -> Dict[str, Any]:
        return self._req("POST", "/v1/encode", {"text": text, "allow_special": allow_special})

    def decode(self, tokens: List[int]) -> Dict[str, Any]:
        return self._req("POST", "/v1/decode", {"tokens": tokens})

    def count(self, text: str) -> Dict[str, Any]:
        return self._req("POST", "/v1/count", {"text": text})

    def truncate(self, text: str, max_tokens: int) -> Dict[str, Any]:
        return self._req("POST", "/v1/truncate", {"text": text, "max_tokens": max_tokens})

    def chunk(self, text: str, max_tokens: int = 128, overlap: int = 16) -> Dict[str, Any]:
        return self._req("POST", "/v1/chunk", {"text": text, "max_tokens": max_tokens, "overlap": overlap})
