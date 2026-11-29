# REA/Ghidra probe: stock `zte_tpd.ko`

This is a read-only provider validation. It demonstrates that the pinned Linux REA/Ghidra lane can open the stock ARM64 kernel module and produce a bounded inventory. It does not validate reconstructed source or promote any function status.

## Input and provenance

- Source repository: `Coding-BR/zte-kernel-nx809j-drivers`
- Source branch at collection: `codex/zte-tpd-firmware-allocation-hardening`
- Source commit: `e9101232ceb98edd6203ea9969485c44b2ee9020`
- Source path: `reference_modules/stock/zte_tpd.ko`
- Git blob at that commit matched the selected working-tree file; the surrounding legacy checkout has unrelated uncommitted changes and was left untouched.
- Target SHA-256: `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`
- Target size: 633,536 bytes

## Pinned environment

- Docker base: `node:24.22.1-bookworm-slim`, digest `be8204d4bd327363357f532187b752ff62759c31bedf98e9e18fc08c9cbd605c`
- Node.js/npm: `24.22.1` / `11.19.1`
- REA: `rea-agents@6.10.1`
- Ghidra: `12.2`
- Java: Eclipse Temurin `25.0.5.1+2`
- Docker Compose network: disabled
- Official kernel tree and legacy source mount: read-only

The tool catalog identity recorded by REA is 204 CLI commands, 263 MCP tools and 6 prompts. Its tool digest is `ce195f28c7f286af9ee1a4174e5a9d54eda490e95a913c48592316740bd34bf1`; the complete counts and digests are in `tools/toolchain.lock.json`.

## Result

- Operation: `binary_overview`
- Provider: Ghidra `12.2`, via REA `6.10.1`
- Evidence ID: `ev_9ee9216436280eeef5ac2eb45296f63dc10ada75dc6040a7c08aa3408016d9c2`
- Evidence file: [`2026-11-28-zte_tpd-stock-inspect.json`](2026-11-28-zte_tpd-stock-inspect.json)
- Evidence-file SHA-256: `17a4695bf99ef8941c35cf8dc9421f77e7a0afac48999a6eb09f7a8952ea0154`
- Architecture: ARM64; format: ELF
- Inventory: 56 segments, 657 procedures and 2,812 defined strings
- Discovery coverage: `unknown`
- Confidence/authority: `derived` / `shipped-artifact`
- `raw_result` is null; the record contains inventory metadata, not the module bytes or function pseudocode.

## Limits and interpretation

REA completed the provider request. Its inventory coverage remains `unknown`; it does not prove Ghidra discovered every function, establish behavioral equivalence, or validate any reconstruction map entry. The report must not be used as an offline-exact or hardware-pass signal.

REA records Ghidra issue `ghidra-10154`: an AArch64 byte-offset bounded switch may be left as an indirect branch. Any affected function needs an independent control-flow check against assembly and another artifact. The report also carries an x86-64 jump-table limitation that does not apply to this ARM64 input.

The selected Ghidra doctor scope passed. The broader doctor environment is not fully configured because Hopper, IDA, JADX, Kuna and the interactive REA skill are absent. No global agent registration was changed; none is required for the Docker CLI lane.
