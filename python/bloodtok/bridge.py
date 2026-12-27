"""Zero-dependency ctypes bridge to native Blood `bloodtok.dll` / `libbloodtok.so` / `libbloodtok.dylib`."""

from __future__ import annotations

import ctypes
import os
import platform
from pathlib import Path
from typing import List, Optional


def _default_lib_candidates() -> list[Path]:
    sysname = platform.system().lower()
    if sysname == "windows":
        names = ["bloodtok.dll"]
    elif sysname == "darwin":
        names = ["libbloodtok.dylib", "bloodtok.dylib"]
    else:
        names = ["libbloodtok.so", "bloodtok.so"]

    here = Path(__file__).resolve()
    roots = [
        here.parents[2] / "dist",
        Path.cwd() / "dist",
    ]
    if sysname == "windows":
        local_app = os.environ.get("LOCALAPPDATA", "")
        if local_app:
            roots.append(Path(local_app) / "Programs" / "ZapD" / "bin")
            roots.append(Path(local_app) / "Programs" / "BloodTok" / "bin")

    env_override = os.environ.get("BLOODTOK_LIB_PATH")
    cands: list[Path] = []
    if env_override:
        cands.append(Path(env_override))
    for r in roots:
        for n in names:
            cands.append(r / n)
    return cands


class BloodTokBridge:
    """In-process native Blood Byte-Level BPE Tokenizer bridge."""

    def __init__(self, lib_path: Optional[str | Path] = None) -> None:
        if lib_path is not None:
            resolved = Path(lib_path)
        else:
            resolved = next((p for p in _default_lib_candidates() if p.exists()), None)
            if resolved is None:
                raise FileNotFoundError(
                    "Could not locate bloodtok shared library. Build with "
                    "`blood build bloodtok --emit cdylib -o dist/bloodtok.dll` or set BLOODTOK_LIB_PATH."
                )
        self.lib_path = resolved
        self._lib = ctypes.CDLL(str(resolved))

        self._lib.bloodtok_version_abi.argtypes = []
        self._lib.bloodtok_version_abi.restype = ctypes.c_uint32

        self._lib.bloodtok_count_tokens.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
        self._lib.bloodtok_count_tokens.restype = ctypes.c_uint64

        self._lib.bloodtok_encode.argtypes = [
            ctypes.c_char_p,
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.c_size_t,
        ]
        self._lib.bloodtok_encode.restype = ctypes.c_uint64

        self._lib.bloodtok_decode.argtypes = [
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.c_size_t,
            ctypes.c_void_p,
            ctypes.c_size_t,
        ]
        self._lib.bloodtok_decode.restype = ctypes.c_uint64

        self._lib.bloodtok_truncate_budget.argtypes = [
            ctypes.c_char_p,
            ctypes.c_size_t,
            ctypes.c_uint64,
            ctypes.c_void_p,
            ctypes.c_size_t,
        ]
        self._lib.bloodtok_truncate_budget.restype = ctypes.c_uint64

    def version_abi(self) -> int:
        return int(self._lib.bloodtok_version_abi())

    def count_tokens(self, text: str) -> int:
        raw = text.encode("utf-8")
        return int(self._lib.bloodtok_count_tokens(raw, len(raw)))

    def encode(self, text: str) -> List[int]:
        raw = text.encode("utf-8")
        cap = max(len(raw) + 16, 64)
        arr = (ctypes.c_uint32 * cap)()
        n = int(self._lib.bloodtok_encode(raw, len(raw), arr, cap))
        return [int(arr[i]) for i in range(n)]

    def decode(self, ids: List[int]) -> str:
        n = len(ids)
        arr = (ctypes.c_uint32 * max(n, 1))(*ids)
        cap = max(n * 16 + 128, 256)
        out_buf = ctypes.create_string_buffer(cap)
        written = int(self._lib.bloodtok_decode(arr, n, ctypes.addressof(out_buf), cap))
        return out_buf.raw[:written].decode("utf-8", errors="replace")

    def truncate_budget(self, text: str, max_tokens: int) -> str:
        raw = text.encode("utf-8")
        cap = max(len(raw) + 64, 128)
        out_buf = ctypes.create_string_buffer(cap)
        written = int(
            self._lib.bloodtok_truncate_budget(raw, len(raw), int(max_tokens), ctypes.addressof(out_buf), cap)
        )
        return out_buf.raw[:written].decode("utf-8", errors="replace")


_DEFAULT_BRIDGE: Optional[BloodTokBridge] = None


def _bridge() -> BloodTokBridge:
    global _DEFAULT_BRIDGE
    if _DEFAULT_BRIDGE is None:
        _DEFAULT_BRIDGE = BloodTokBridge()
    return _DEFAULT_BRIDGE


def version_abi() -> int:
    return _bridge().version_abi()


def count_tokens(text: str) -> int:
    return _bridge().count_tokens(text)


def encode(text: str) -> List[int]:
    return _bridge().encode(text)


def decode(ids: List[int]) -> str:
    return _bridge().decode(ids)


def truncate_budget(text: str, max_tokens: int) -> str:
    return _bridge().truncate_budget(text, max_tokens)
