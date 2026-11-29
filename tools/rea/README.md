# REA toolchain

The static-analysis lane is pinned in `tools/toolchain.lock.json`: Node.js 24.22.1, `rea-agents@6.10.1`, Ghidra 12.2 and Eclipse Temurin JDK 25.0.5.1+2. The Linux image pins its base image digest and verifies both downloaded archives by SHA-256.

The REA CLI and generated tool catalog were checked against the official `morluto/rea` source and npm package on 2026-11-28. The lock records the command/tool/prompt counts and catalog digests so later upgrades can be compared without guessing tool names. The pinned container reports Node 24.22.1 and npm 11.19.1.

From PowerShell at the repository root, run the provider check inside Docker:

```powershell
.\tools\rea\run.ps1 doctor --provider ghidra --json
```

The script mounts the official kernel tree and the legacy evidence repository read-only. The container root filesystem is read-only; only temporary memory filesystems and the ignored `tools/rea/runs` output directory are writable. Linux is the required REA lane for AArch64 ELF modules (`.ko`). The experimental Windows provider does not accept those kernel ELF targets.

The image installs only the static-analysis dependencies with `npm ci --omit=optional`. This omits the optional Frida package, which is not part of static Ghidra analysis and currently causes three moderate findings in a full `npm audit`. The omitted dynamic instrumentation dependency must be reviewed as a separate toolchain change before use.

A read-only provider probe inspected the stock `zte_tpd.ko` through Ghidra in this container. The Evidence JSON and interpretation are versioned in [`docs/rea/2026-11-28-zte_tpd-stock-inspect.json`](../../docs/rea/2026-11-28-zte_tpd-stock-inspect.json) and its adjacent report. The provider returned an ARM64 ELF inventory (56 segments, 657 procedures, 2,812 strings); discovery coverage is `unknown`, so these counts do not assert a complete inventory or source equivalence. The doctor’s selected Ghidra scope is healthy. Its broader environment flag remains false because optional Hopper, IDA, JADX and Kuna integrations and the interactive REA skill are not configured; they are not dependencies for this pinned Ghidra lane.

Ghidra 12.2 has a documented AArch64 byte-switch/jump-table defect. For every function using a computed branch, bounds mask, or jump table, compare REA output with Ghidra disassembly and an independent artifact such as compiler assembly, relocation/call-site evidence, or a second disassembler. Record uncertainty instead of accepting a decompilation whose control flow cannot be reconciled. Never treat a map label or decompilation alone as proof of whole-driver equivalence.

For a local Windows-only package check, use Node.js 24.22.1 and run `npm ci --omit=optional`; then `npm run doctor:ghidra`. The Windows provider result is not evidence that a `.ko` file was analyzed.

## Device collection belongs to the local MCP

There is no Android companion app or APK installer in the current workflow. The computer-side [NX809J local MCP](https://github.com/Coding-BR/nx809j-driver-lab-mcp) talks to the rooted phone through authorized ADB, runs only explicitly requested local commands, and signs evidence on the computer before publishing it to the Hub. REA/Ghidra analysis remains offline and does not require installing a package on the phone.

Do not put device access, root commands, or APK installation behind a Hub endpoint. The public Hub receives signed evidence and serves project data; ADB and `su 0` stay on the contributor's workstation.
