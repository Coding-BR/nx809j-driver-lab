# ReAgent protocol for NX809J

This environment pins `auto-re-agent==0.4.0` with its `ghidra-bridge` extra and `ghidra-ai-bridge==0.2.0` under Python 3.12.10. `uv.lock` contains the resolved package versions and artifact hashes. Direct package provenance and verified artifact digests are recorded in [`../toolchain.lock.json`](../toolchain.lock.json).

## Install the pinned environment

Install the official `uv` 0.13.10 release (Windows command below; the x64 archive SHA-256 is in `tools/toolchain.lock.json`), then run from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -c "irm https://releases.astral.sh/github/uv/releases/download/0.13.10/uv-installer.ps1 | iex"
uv --version
uv sync --locked --project tools/reagent
uv run --locked --project tools/reagent re-agent --version
uv run --locked --project tools/reagent re-agent --config tools/reagent/re-agent.yaml.example doctor
```

The project creates an isolated `.venv`. Do not use an unpinned global `pip install` for this workflow.

## Standard sequence

1. Start with the synthetic fixture and a disposable Ghidra project. Do not begin on a production driver.
2. Compile the fixture as an ARM64 ELF object with the same Clang toolchain used by the target kernel build. Record the compiler version and binary hash in the run record; do not call the fixture reproducible until that toolchain identity is verified. Keep the object, Ghidra database, exports, candidate code, and logs outside Git.
3. From `tools/reagent/fixture`, run `uv run --project .. ghidra-bridge init`; set the Ghidra project and program paths in the generated `ghidra-bridge.yaml`.
4. Import the fixture object into Ghidra, run `ghidra-bridge export all`, then `ghidra-bridge info`. Confirm the function and exports exist before proceeding.
5. Copy `../re-agent.yaml.example` to the fixture workspace as `re-agent.yaml`. Set `project_profile.source_root` to `src`, and keep the run bounds at one function, two review rounds, two investigations, and one attempt. Run `uv run --project .. re-agent --config re-agent.yaml doctor` from the fixture directory.
6. Create a one-function plan and inspect its identity, selected functions, call edges, and evidence gaps:

   ```powershell
   uv run --project .. re-agent plan --address 0x<fixture-function-address> --max-depth 2 --max-functions 5 --output reports/re-agent/fixture-plan.json
   uv run --project .. re-agent reverse --manifest reports/re-agent/fixture-plan.json --dry-run
   ```

7. Only after the plan and source identity match the fixture, execute one function with `uv run --project .. re-agent reverse --manifest reports/re-agent/fixture-plan.json --max-functions 1`. Review the generated code, per-call logs, evidence graph, validation, and parity separately.
8. Export the recorded evidence with `uv run --project .. re-agent evidence --manifest reports/re-agent/fixture-plan.json --output reports/re-agent/fixture-evidence`, then inspect `uv run --project .. re-agent status --manifest reports/re-agent/fixture-plan.json --format json`.

Use `re-agent <command> --help` before relying on flags. The CLI command set can change, so the exact installed version and lockfile are authoritative.

The committed fixture source is [`fixture/src/fixture.c`](fixture/src/fixture.c). Build it as an ARM64 ELF object with the same Clang toolchain used by the target kernel build, for example `clang --target=aarch64-linux-gnu -O1 -fno-inline -fno-pic -c src/fixture.c -o build/fixture.o`. Record the compiler version and binary hash in the run record. The official kernel configuration declares Android Clang `r536225` at `kernel_platform/common/build.config.constants`; this version is listed in the [official AOSP Android Clang prebuilts](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/refs/heads/main/clang-r536225/). The kernel config expects its Linux binary under `kernel_platform/common/prebuilts/clang/host/linux-x86/clang-r536225/bin`, but that binary is absent from the extracted tree. The installed Android NDK r28c contains Clang `19.0.1` revision `r530567e` as a Windows x86_64 binary, so it is not an equivalent target compiler. The exact configuration hashes, host candidate fingerprint, and pending toolchain requirement are recorded in [`../toolchain.lock.json`](../toolchain.lock.json). Do not call a fixture build reproducible until the Linux `r536225` binary is obtained and hashed.

## Driver-specific gates

`re-agent.yaml.example` disables candidate validation deliberately. A real driver must not inherit that exploratory setting. Before executing a driver function, configure reviewed build and test argument arrays that compile the candidate in an isolated copy; record what each gate observes. Enable `trust_configured_commands` only after those project-owned commands have been reviewed. Run one function, inspect the evidence gaps and structural/parity results, and keep the candidate separate from both the legacy source and the official kernel tree.

Do not run bulk manifests against `zte_tpd` historical tasks. The migration manual marks its existing attempts as non-idempotent. Do not let generated output write to the official kernel. A passing build, parity result, or candidate review is not proof of whole-driver equivalence; firmware identity, source/build integration, independent review, and physical-device validation remain separate gates.

## Credential and output handling

Use an authenticated local Codex CLI session (`codex login` as required by the installed CLI). The sample selects the local `codex` provider and contains no API key. Prompt/response logs and knowledge graphs may contain proprietary evidence, so keep `reports/re-agent`, `re-agent-progress.json`, Ghidra databases, exports, and all temporary candidates untracked.

## Orchestrator

Agent Orchestrator 0.15.6 is optional. Its `ao.exe` is bundled in the desktop app under `resources/daemon`; it is not installed from the frozen npm launcher. `ao doctor` checks the local environment, while project registration and session commands need the desktop daemon. Use it only to coordinate agents; it does not replace the per-function protocol above.
