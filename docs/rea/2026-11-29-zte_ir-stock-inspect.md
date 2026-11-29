# REA/Ghidra probe: stock `zte_ir.ko`

This is a read-only provider inspection of the stock IR module. It adds a bounded inventory for the next reconstruction review; it does not validate reconstructed source or approve migration into the official kernel.

## Input and provenance

- Source repository: `Coding-BR/zte-kernel-nx809j-drivers`
- Source commit: `52d5f8deea2abed326e90fb27bd3d67700f29b4a`
- Source path: `reference_modules/stock/zte_ir.ko`
- Git blob: `28d49b5bc61655520b1baf83af3aaa1684030d6d`
- Target SHA-256: `b7a70d47bbdad67e184f968808b2c448172fc1ff16bb22e80b9beaa08d9641a1`
- Target size: 26,736 bytes
- The selected local file hash matched the stock artifact and the map's stock hash.
- Map: `kernel_development/drivers/reconstructed/zte_ir/reconstruction_map.json` (8 functions; O10 independent review pending; hardware validation deferred).

## Pinned environment and boundary

- Docker image: `nx809j-rea:6.10.1-ghidra-12.2`
- Base image digest, REA version, Ghidra version, Node/npm, and JDK pins: [`toolchain.lock.json`](../../tools/toolchain.lock.json)
- REA: `rea-agents@6.10.1`; Ghidra: `12.2`; Node.js/npm: `24.22.1` / `11.19.1`; Temurin JDK: `25.0.5.1+2`
- Container network was disabled, its root filesystem was read-only, and the stock artifact mount was read-only. The official kernel tree and legacy source tree were not mounted.
- Only a sanitized count/provenance summary is committed. Module bytes and pseudocode were not persisted.

## Result

- Operation: `binary_overview`
- Evidence ID: `ev_f390287c50d07248a7d58a981eb159e5047f77e5e597bbe72690cdd7f0adf73c`
- Architecture/format: ARM64 / ELF
- Inventory: 48 segments, 56 procedures, 230 defined strings
- Discovery coverage: `unknown`
- Confidence/authority: `derived` / `shipped-artifact`
- Sanitized summary: [`2026-11-29-zte_ir-stock-inspect.json`](2026-11-29-zte_ir-stock-inspect.json)

## Limits and migration status

REA completed the provider request, but its inventory coverage is `unknown`; the counts do not prove that every function or string was discovered. Ghidra 12.2 reports an AArch64 byte-offset jump-table limitation for certain switch shapes. This overview did not determine whether `zte_ir` contains that shape, so any relevant switch requires instruction-level review.

The inspection does not prove equivalence of the eight mapped functions, complete driver reconstruction, independent O10 review, or hardware behavior. The official kernel still has no approved destination mapping for `zte_ir`; no source was copied into that tree.
