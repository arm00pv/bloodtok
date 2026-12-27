"""End-to-end verification for BloodTok Python SDK (`bloodtok.dll` ctypes FFI)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bloodtok


def main() -> None:
    assert bloodtok.version_abi() == 100
    sample = "pub fn zapd_propose_block() -> Vec<u32> { // café 日本語 ⚡ 2026 <|im_end|> }"
    ids = bloodtok.encode(sample)
    assert len(ids) > 0 and len(ids) < len(sample.encode("utf-8"))
    dec = bloodtok.decode(ids)
    assert dec == sample, f"lossless round-trip failed: {dec!r} != {sample!r}"

    trunc = bloodtok.truncate_budget(sample, 6)
    assert bloodtok.count_tokens(trunc) <= 6
    print(f"OK: BloodTok native Blood ctypes FFI SDK verified ({len(sample.encode('utf-8'))} bytes -> {len(ids)} tokens, lossless)!")


if __name__ == "__main__":
    main()
