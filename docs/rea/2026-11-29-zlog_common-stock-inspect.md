# REA/Ghidra probe: stock `zlog_common.ko`

This is a bounded offline inspection of the exact stock module. It extends the
REA lane to the logging driver whose provider source is not present in the
official extracted tree. The results are inventory and symbol evidence only;
they do not complete or promote the reconstruction.

## Artifact and source identity

- Legacy repository: `Coding-BR/zte-kernel-nx809j-drivers`
- Commit: `52d5f8deea2abed326e90fb27bd3d67700f29b4a` (clean checkout)
- Stock module: `reference_modules/full_vendor_boot/zlog_common.ko`
- Git blob: `d46a6f36892065e2c1e5a7b8593a0cbe83a597e6`
- SHA-256: `cc84a3119927bc189fb60a2d2d5e339e93e5ab0bb127316a1fd4f4ccfcad8da0`
- Size: 34,712 bytes; the file hash matches the map's stock hash.
- Reconstruction map: `kernel_development/drivers/reconstructed/zlog_common/reconstruction_map.json`
- Map Git blob: `85592d15446dc8aa86ed3e7e2fa85959e54170b5`
- Map SHA-256: `52dd8bc70738d3e0b23ede796fc8a7cea8e036425614db1cd195a09ba536b8dd`
- Candidate module SHA-256: `f8666e5c1cbbf446407c5488074fa33f973e206e02a7d54bf6e14a1f5b642457`

## Pinned analysis and boundary

- Docker image: `nx809j-rea:6.10.1-ghidra-12.2`
- Local image ID: `sha256:2b1e906fe3bd453431a2eb182ec26a983ecae320ea9457a885810ddf1f1ced66`
- REA: `rea-agents@6.10.1`; Ghidra: `12.2`; Node.js: `24.22.1`; JDK: `25.0.5.1+2`
- The container had networking disabled, a read-only root filesystem, and a read-only bind mount containing only this module. No kernel or source tree was mounted. Only bounded summary fields were retained; raw REA output, module bytes, and pseudocode were not saved.

## Results

REA `inspect` returned Evidence ID
`ev_c083c8287c7068bce25987b29779345851789c4939b2e84e2e15a4fc02908d88` for
the exact ARM64 ELF hash above. Its inventory reported 44 segments, 65
procedures, and 309 strings. `inventory_coverage.discovery_coverage` is
`unknown`; the counts do not prove completeness.

A separate `search --kind procedures --mode regex` against the same artifact
returned Evidence ID
`ev_103db48c7464701b1008cd836124763c0249d009fd1e25df6398bba42b898350`. It
matched 12 of the 13 names in the reconstruction map. Ghidra reported
`imported` as the origin of those symbol labels.
[Ghidra SourceType reference](https://ghidra.re/ghidra_docs/api/ghidra/program/model/symbol/SourceType.html#IMPORTED)

An independent read of the same hashed module's `.symtab` with pyelftools
0.33 found all 12 matches defined as `STT_FUNC`. Eleven are in `.text` and
`zlog_comm_create_ctrl_dev` is in `.init.text`. Five symbols have global
binding and seven have local binding. Both name checks missed the exact
label `zlog_common_init`. The ELF defines `init_module` in `.init.text`.
The correspondence between that entry point and the reconstruction map
requires instruction review.

## Reconstruction and migration status

The map records 13 reviewed stock-to-source mappings, reproducible candidate
builds, and static assembly and KCFI evidence. Independent review of the
current candidate is pending and controlled hardware validation is deferred.
The legacy repository tracks a separate lifetime review under
`reverse_engineering/validation/reconstructed/zlog_common/attestation/lifetime_sync_risk_audit_20261103`.
Its runtime reachability remains unresolved.

The migration triage still finds no provider implementation or approved
destination for `zlog_common`. The official extracted kernel's full source
identity is unproven. No source was copied, no destination was approved, and
the REA result is not evidence of semantic equivalence or hardware behavior.
