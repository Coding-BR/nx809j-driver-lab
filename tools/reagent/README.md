# ReAgent protocol for NX809J

This repository pins `auto-re-agent==0.4.0`, `ghidra-ai-bridge[headless]==0.2.0`, PyGhidra 3.2.0, JPype1 1.7.1, and Python 3.12.10. `uv.lock` contains the resolved versions and package hashes. The Docker bridge image installs the pinned Linux `uv` 0.13.10 release and runs without network access. See [`../toolchain.lock.json`](../toolchain.lock.json) and the [fixture run record](../../docs/rea/2026-11-29-reagent-fixture-run.json) for verified identities and results.

## Runtime and inputs

Use Docker Desktop and the official kernel tree at `NX809J_Android16_kernel(6.12.23)`. Both the official kernel and legacy evidence checkout are mounted read-only in the REA and bridge containers. Run data lives under `tools/rea/runs/`, which is ignored by Git. Do not place Ghidra projects, prompt logs, exports, generated source, or firmware in tracked paths.

From the repository root, set the roots if they differ from the sibling-directory defaults:

```powershell
$env:NX809J_KERNEL_ROOT = 'C:\path\to\NX809J_Android16_kernel(6.12.23)'
$env:NX809J_LEGACY_ROOT = 'C:\path\to\zte-kernel-nx809j-drivers'
```

The setup script downloads the official Windows `uv` 0.13.10 asset, verifies its SHA-256 from `tools/toolchain.lock.json`, installs Python 3.12.10 under ignored run storage, and syncs the locked host environment used with the authenticated local Codex CLI:

```powershell
powershell -ExecutionPolicy Bypass -File tools/reagent/setup-reagent.ps1
```

The project sample enables required validation and deliberately contains no trusted commands. Its doctor/reverse gate stays closed until a project-specific profile has reviewed build and test commands.

Check the pinned REA container and bridge CLI:

```powershell
powershell -ExecutionPolicy Bypass -File tools/rea/run.ps1 doctor --provider ghidra --json
powershell -ExecutionPolicy Bypass -File tools/reagent/prepare-kernel-clang.ps1
powershell -ExecutionPolicy Bypass -File tools/reagent/run-bridge.ps1 -RunDirectory fixture --help
```

The Clang setup script downloads the archive pinned in `tools/toolchain.lock.json`, checks its byte count and SHA-256, extracts it into ignored run storage, and checks the compiler binary hash and version. It reuses a matching local archive and leaves mismatched or partial data untouched. The bridge runner creates the selected run directory below `tools/rea/runs/`, constrains the container working directory to it, and refuses paths outside that root. Run `init` in a disposable run directory to create a Ghidra Bridge config; review its project and export paths before using it.

## Verified synthetic lane

The kernel build configuration declares Linux-host Android Clang `r536225`. Its exact AOSP archive is pinned by commit and SHA-256 in `tools/toolchain.lock.json`; the extracted compiler binary hash is recorded there. The synthetic fixture was compiled twice with the same flags and both AArch64 ELF relocatable objects had the same SHA-256. This verifies reproducibility for this fixture and compiler, not a full kernel build.

The reference run used Ghidra 12.2 and REA 6.10.1 in the pinned Linux container, imported the fixture object with `analyzeHeadless`, exported function JSON with Ghidra Bridge, and produced a one-function ReAgent plan. The experiment is recorded in [`2026-11-29-reagent-fixture-run.json`](../../docs/rea/2026-11-29-reagent-fixture-run.json). Do not reuse its temporary database or generated code as driver source.

## Per-function workflow

1. Start with a synthetic fixture in a disposable directory. Do not begin with a production driver. The included `generic-cpp` profile is for fixtures; it is not a Linux-kernel profile.
2. Confirm source, object, compiler, Ghidra program, language, image base, and hashes before planning. Inspect assembly, control flow, relocations, P-Code, and decompilation together; a clean import or complete inventory does not prove semantic correctness.
3. Run the ReAgent doctor, plan at most five functions to depth two, and inspect the plan identity, chosen function, call edges, and evidence gaps. Dry-run before execution.
4. Execute no more than one function at a time, with the bounded settings in `re-agent.yaml.example`. Review model output against the binary evidence. Model checker `PASS` and ReAgent status `accepted` are not correctness proof.
5. Candidate validation must be enabled and return `PASS` for required build, test, and verified gates. `UNKNOWN`, disabled validation, missing checks, unreviewed commands, or a mismatch with disassembly/P-Code means reject the candidate and stop promotion. Configure project-owned build and test commands only after review, run them against an isolated candidate copy, and enable `trust_configured_commands` only after auditing each command. The sample deliberately has empty command arrays and trust disabled, so ReAgent cannot execute a candidate until a project-specific profile is prepared.
6. Keep candidate code separate from the legacy checkout and official kernel. Promotion requires independent review, build integration, ABI/KMI checks, firmware identity where applicable, and the applicable device-validation protocol.

The first fixture run exposed why this gate is mandatory: ReAgent returned `accepted` with its objective checker passing, while candidate validation was disabled and `UNKNOWN`. Its generated loop advanced the pointer before loading, unlike the object's post-indexed load. The run is therefore a rejected semantic candidate, not a successful reconstruction. The discrepancy is explicitly preserved in its evidence record.

## Historical tasks and credentials

Do not bulk-replay prior `zte_tpd` manifests; the migration manual marks those attempts non-idempotent. Do not let generated output write into the official kernel. A passing build, parity result, or candidate review alone does not establish whole-driver equivalence.

Use an authenticated local Codex CLI session. The sample selects `gpt-5.6-terra` with the local `codex` provider and contains no API key. The model must be available to the contributor's account and installed CLI. Prompt/response logs and knowledge graphs can contain proprietary evidence; keep all run artifacts untracked.

Agent Orchestrator 0.15.6 is optional. Its desktop-bundled `ao.exe` can coordinate agents, but it does not replace the per-function evidence and validation protocol.
