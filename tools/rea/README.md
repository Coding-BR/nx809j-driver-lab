# REA toolchain

The static-analysis lane is pinned in `tools/toolchain.lock.json`: Node.js 24.22.1, `rea-agents@6.10.1`, Ghidra 12.2 and Eclipse Temurin JDK 25.0.5.1+2. The Linux image pins its base image digest and verifies both downloaded archives by SHA-256.

From PowerShell at the repository root, run the provider check inside Docker:

```powershell
.\tools\rea\run.ps1 doctor --provider ghidra --json
```

The script mounts the official kernel tree and the legacy evidence repository read-only. The container root filesystem is read-only; only temporary memory filesystems and the ignored `tools/rea/runs` output directory are writable. Linux is the required REA lane for AArch64 ELF modules (`.ko`). The experimental Windows provider does not accept those kernel ELF targets.

The image installs only the static-analysis dependencies with `npm ci --omit=optional`. This omits the optional Frida package, which is not part of static Ghidra analysis and currently causes three moderate findings in a full `npm audit`. The omitted dynamic instrumentation dependency must be reviewed as a separate toolchain change before use.

Ghidra 12.2 has a documented AArch64 byte-switch/jump-table defect. For every function using a computed branch, bounds mask, or jump table, compare REA output with Ghidra disassembly and an independent artifact such as compiler assembly, relocation/call-site evidence, or a second disassembler. Record uncertainty instead of accepting a decompilation whose control flow cannot be reconciled. Never treat a map label or decompilation alone as proof of whole-driver equivalence.

For a local Windows-only package check, use Node.js 24.22.1 and run `npm ci --omit=optional`; then `npm run doctor:ghidra`. The Windows provider result is not evidence that a `.ko` file was analyzed.

## NX809J China ROM APK installation

The NX809J China ROM has a RedMagic Developer option, `Settings.System adb_install_enabled`, that must equal `1` before ADB installs can create a Package Manager session. The project [RedMagicX](https://github.com/XPRAMT/RedMagicX) documents this device-specific setting. The local installer MCP can enable it with `su` and leave it enabled, then install through normal `adb install`. It does not require an app-store account and does not write files into `/data/app` directly.
