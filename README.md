# BloodTok (`v0.1.0`) — Zero-Dependency Native Blood Byte-Level BPE Tokenizer

**100% Native [Blood](https://blood-lang.org/) (`v0.0.24`)** • **Zero Runtime Dependencies** • **Zero `std.Unsafe`** • **Zero Lint Findings** • **Formally Verified (`pkg/verify`, 550 adversarial trials)**

BloodTok is Pillar #4 of the native Blood AI Agent stack alongside **[ZapD](https://github.com/arm00pv/zapd)**, **[VaultIR](https://github.com/arm00pv/vaultir)**, and **[CageMCP](https://github.com/arm00pv/cagemcp)**.

It compiles into a single **~650 KiB native executable (`bloodtok`)**, **~150 KiB C-ABI shared library (`bloodtok.dll` / `libbloodtok.so` / `libbloodtok.dylib`)**, and zero-dependency `pip`-installable Python SDK (`import bloodtok`).

## Core Capabilities
- **Zero-Regex `O(N)` Pre-Tokenizer (`src/pretok.blood`):** Deterministic `cl100k_base` / `o200k_base`-style word, contraction, 1–3 digit run, whitespace, and punctuation splitter (zero ReDoS).
- **100% Lossless Byte-Level BPE (`src/bpe.blood`):** Base 256 byte tokens + lowest-rank-first BPE merges + special token matching (`<|endoftext|>`, `<|im_start|>`, `<|im_end|>`), built-in `bloodtok-code-v1` vocab, **in-engine BPE corpus trainer**, **native OpenAI `.tiktoken` loader** (built-in Base64 decoder), and **BLAKE3-256 authenticated `.btok` binary format**.
- **Exact Token-Budget Truncation & Overlapping Chunker:** Formally proven to enforce `count_tokens(out) <= max_tokens` while never splitting multi-byte UTF-8 scalars — ideal for `ZapD` `ctxir` strata budgeting and `VaultIR` chunking.
- **HTTP/1.1 Keep-Alive Service + Live Color-Coded `/ui` Token Visualizer (`:8794`).**

## Quick Start
```bash
bloodtok bench
bloodtok encode --text "pub fn main() -> u8 { 0 }" --json
bloodtok train corpus.txt --vocab-size 1024 --out domain.btok
bloodtok serve --port 8794
```

## Install via Package Managers
- **Windows (Scoop):** `scoop install arm00pv/bloodtok`
- **macOS / Linux (Homebrew):** `brew install arm00pv/tap/bloodtok`

## Formal `pkg/verify` Proofs (`src/bloodtok_tests.blood` — 550 Trials)
1. **Pre-Tokenizer Exact Partitioning (150 trials):** Concatenating all emitted spans ALWAYS equals exact input bytes.
2. **Byte-Level BPE Lossless Round-Trip (150 trials):** `decode_str(encode(x)) == x` across mixed ASCII, UTF-8 accents, CJK, emoji, newlines, and code.
3. **Budget Truncation Guarantee (150 trials):** `truncate_to_budget(x, K)` ALWAYS yields valid UTF-8 with `count_tokens <= K`.
4. **BLAKE3 `.btok` Tamper Detection (100 trials):** Round-trip preserves exact token IDs and flipping any single bit fails with `ChecksumMismatch`.

## License
Apache-2.0
