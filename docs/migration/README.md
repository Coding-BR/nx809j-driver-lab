# Official kernel migration discovery

This directory records read-only checks for mapping the reconstructed driver
corpus to the extracted NX809J Android 16 kernel tree.

## Current evidence

[`official-tree-symbol-candidates-2026-11-29.json`](official-tree-symbol-candidates-2026-11-29.json)
is an exploratory exact-name scan of 24 reconstruction maps against the local
official tree. It found candidate files for 11 drivers, but **zero reviewed
destination mappings**. The report is intentionally `EXPLORATORY_ONLY`; every
candidate remains `UNASSESSED_HOLD_FOR_MANUAL_REVIEW`.

The two largest name clusters are:

- `gpio_keys_nubia`: 22 of 24 mapped names occur in
  `kernel_platform/common/drivers/input/keyboard/gpio_keys.c`.
- `zte_tpd`: 8 of 366 mapped names occur in
  `vendor/qcom/opensource/touch-drivers/synaptics_tcm/synaptics_tcm_core.c`.

The `zte_tpd` overlap is sparse. The `aw9620x` overlap points at a file under
`audio-kernel/dsp/aw882xx`; that path must not be accepted as the target source
without review.

All matches are exact identifier text occurrences; they can be calls,
declarations, comments, or unrelated functions. They do not establish function
identity, source equivalence, module membership, or NX809J behavior.

The follow-up review
[`reviews/gpio_keys_nubia-path-review-2026-11-29.json`](reviews/gpio_keys_nubia-path-review-2026-11-29.json)
keeps `gpio_keys.c` as a partial generic-base candidate only. Two mapped names,
`gpio_keys_show_GamekeyStatus` and `gpio_keys_store_GamekeyStatus`, are absent.
The source tree builds `gpio_keys.o` under `CONFIG_KEYBOARD_GPIO` and has no
`gpio_keys_nubia` build reference. No destination mapping is approved.

The focused target-binding audit
[`reviews/gpio_keys_nubia-target-binding-audit-2026-11-29.json`](reviews/gpio_keys_nubia-target-binding-audit-2026-11-29.json)
confirms the device-specific distinction at runtime: the NX809J has the stock
`gpio_keys_nubia.ko` loaded, bound to `gpio-keys_nubia`, and exposes a readable
`GamekeyStatus` attribute. Its installed module SHA-256 matches the legacy
stock artifact. The official tree overlay requests `gpio-keys_nubia`, while
the common source only matches `gpio-keys`; therefore the common driver is not
the target implementation. The Docker candidate remains a separate snapshot:
its map and current `.ko` agree on SHA-256, but its `STATUS.md` cites another,
older candidate hash. The candidate was not loaded, mapped, or promoted.

The manual's priority triage is recorded in
[`reviews/migration-priority-path-triage-2026-11-29.json`](reviews/migration-priority-path-triage-2026-11-29.json):
`zte_ir` has no exact-name or build-rule hit; `zlog_common` has one hit, a
display client's call to `zlog_register_client`; and `zte_tpd` has an 8/367
name cluster in Synaptics TCM, whose build product is `synaptics_tcm_ts.ko`.
All three stock module hashes match their maps, but none has an approved
destination mapping.

The official tree currently has no `.git` metadata. Marker and matched-file
hashes help review individual observations but do not authenticate the full
tree. Migration therefore remains **HOLD** until the full source snapshot is
pinned and the per-driver source and build mappings are reviewed.

## Reference repository comparison

[`official-root-reference-comparison-2026-11-29.json`](official-root-reference-comparison-2026-11-29.json)
compares the official folder with the remote `main` commit
`efee6f411184886b0fbdaf63fc9db36b3ed96036` from
`Coding-BR/android_kernel_nubia_sm8850_qwjujube`. The remote branch matched
that commit during the scan. This is **not** the source identity of the
official folder: 105,575 commit paths are absent there and 188 paths have
different sizes. The missing paths include 104,002 entries under `decompiled/`,
916 under `kernel_platform/common`, and 606 under `vendor`. Of the size
differences, 59 are symlink representation differences; the remaining size
differences include paths under `kernel_platform/common` and `vendor/qcom`.

This structural check reads the commit tree, not the dirty local checkout, and
does not hash every same-sized file. The differences are sufficient to rule out
byte-for-byte identity with that full repository commit, but they do not
establish the origin or completeness of the extracted official tree. Keep its
identity as **unproven** until an authoritative source archive/commit and a
complete hash manifest are available.

The comparison can be reproduced with a new report path:

```powershell
python tools/migration/compare_official_root_to_reference_commit.py `
  --reference-root <reference-git-checkout> `
  --official-root <official-kernel-tree> `
  --reference <full-commit-id> `
  --remote-branch main `
  --manual-reference-file <manual-v3-extracted-text> `
  --output docs/migration/official-root-reference-comparison-<date>.json
```

## Full content provenance check

[`official-tree-content-provenance-2026-11-29.json`](official-tree-content-provenance-2026-11-29.json)
records a read-only, per-file Git blob comparison against the immutable public
kernel commit. Unlike the path/size scan above, it reads every file in the
extracted tree, computes a deterministic SHA-256 tree fingerprint, and checks
same-path bytes against the selected commit's blob ID. It reads Git objects,
not the dirty reference worktree, and writes only the small JSON report.

An exact blob match proves that particular path's bytes occur in that commit.
Even if every extracted path matches, that does not prove the extraction is
complete or that the commit was the bundle's recorded origin; extra files and
the unrecorded extraction history remain explicit. A mismatch stays outside
the provenance claim and must be traced before source migration.

The completed scan returned `PARTIAL_CONTENT_MATCH`: all 100,871 official
paths were hashed with zero read errors and zero files changing during the
scan. Of these, 95,735 match a blob in the commit exactly, 188 have a size
difference (59 also differ in file type), one has the same size but different
content, and 4,947 are absent from the reference commit. The same-size content
mismatch is `vendor/qcom/opensource/mm-drivers/hw_fence/include/hw_fence_drv_interop.h`:
the reference declares `h_synx` as `u64`, while the official tree declares it
as `u32`. The official-tree content fingerprint is
`c0071bb4138287d8a04469c1a9b0f1aeb65d11b7b85e309f7c09b812ac82685a`.
The selected commit `efee6f411184886b0fbdaf63fc9db36b3ed96036` matched remote
`main` during the scan; Git objects from that commit were used even though the
local reference checkout is dirty. The official tree therefore remains
**unproven as a complete extraction or as originating from that commit**.
No source migration or automatic mapping is authorized by these matches.

Reproduce with a new output path:

```powershell
python tools/migration/verify_official_tree_content_against_git.py `
  --reference-root <public-kernel-git-checkout> `
  --official-root <NX809J_Android16_kernel(6.12.23)> `
  --reference <full-commit-id> `
  --remote-branch main `
  --output docs/migration/official-tree-content-provenance-<date>.json
```

## Existing drivers in the public kernel repository

[`reviews/public-kernel-existing-driver-audit-2026-11-29-v2.json`](reviews/public-kernel-existing-driver-audit-2026-11-29-v2.json)
checks the immutable public kernel commit and the clean legacy driver commit.
The public `main` matched its remote at commit
`efee6f411184886b0fbdaf63fc9db36b3ed96036` (17 July 2026), but its ZTE sources
are historical implementations relative to the newer reconstructed source:

- `zte_ir`: public integrated source differs from the latest source hash; its
  eight matching names do not carry the latest source's O0–O9 gates or prove
  semantic equivalence. O10 and hardware validation remain pending.
- `zte_tpd`: 293 source basenames overlap, but only six files match after CRLF
  normalization. The public tree builds a broad wildcard source set and
  suppresses several compiler warnings; do not treat its historical analysis
  as validation of the current stock module.
- `zlog_common`: the commit has no provider path or build reference. The only
  mapped name in C/H source is `zlog_register_client` in a display client.
  The stock module was checked separately with REA and its ELF symbol table.
  [Stock symbol report](../rea/2026-11-29-zlog_common-stock-inspect.md)

This means the kernel repository's `main` is current with its remote branch,
while the driver source inside that branch is old relative to the current
reconstruction work. Its local checkout also has tracked edits; the audit
reads the immutable Git commit and never syncs or writes either repository.
No destination path is approved. The extracted official tree remains
unidentified, so driver migration stays **HOLD**.

Reproduce the audit by passing an explicitly clean legacy checkout. The script
refuses a dirty legacy tree and writes only its JSON report:

```powershell
python tools/migration/audit_existing_public_driver_sources.py `
  --legacy-root <clean-legacy-driver-checkout> `
  --kernel-repo <public-kernel-git-checkout> `
  --reference <full-public-kernel-commit> `
  --remote-branch main `
  --output docs/migration/reviews/public-kernel-existing-driver-audit-<date>.json
```

### Exact `zte_ir` Git-blob identity

[`reviews/zte-ir-exact-git-blob-audit-2026-11-29.json`](reviews/zte-ir-exact-git-blob-audit-2026-11-29.json)
adds the immutable Git blob IDs and raw `git cat-file` hashes for both public
`zte_ir` source copies. The earlier v2 audit's public source SHA-256 is from
`git archive` materialization on Windows: it contains 516 CRLF line endings and
is not the raw commit blob hash. After line-ending normalization the archive
bytes match the blob. For exact provenance, use blob
`e70399ededecea10ca66a8185cae6dcb5b17d3b3` and SHA-256
`66653741ffdea4afe523226cbb7fe0275de5af7bf76fe57fceb2e635776493cb`.

The clean legacy snapshot at commit `52d5f8deea2abed326e90fb27bd3d67700f29b4a`
contains a reconstructed source file with SHA-256
`dfee2800c5f1205acbebad46802f05a2e6b7b5d071f766f745756170be3b57b0`. All eight
mapped names occur in both files, but their bytes differ. The official extracted
tree has neither public source copy nor its public parent Makefile, has no Git
metadata, and remains of unproven identity. No destination mapping is approved.

Reproduce into a new report path outside all three input roots:

```powershell
python tools/migration/audit_exact_zte_ir_git_blob.py `
  --legacy-root <clean-legacy-driver-checkout> `
  --kernel-repo <public-kernel-git-checkout> `
  --official-root <NX809J_Android16_kernel(6.12.23)> `
  --reference efee6f411184886b0fbdaf63fc9db36b3ed96036 `
  --remote-branch main `
  --output docs/migration/reviews/zte-ir-exact-git-blob-audit-<date>.json
```

The audit refuses a dirty legacy checkout and an existing output file. It reads
the public commit's Git objects rather than its dirty worktree and does not edit
or copy source into either kernel tree.

## Reproduce the scan

Run against a clean, fixed legacy checkout and the official tree. The report
must be written outside both source trees. Choose a new output filename for
each preserved scan; the script refuses to overwrite evidence.

```powershell
python tools/migration/discover_official_tree_symbol_candidates.py `
  --legacy-root <clean-fixed-driver-checkout> `
  --official-root <official-kernel-tree> `
  --manual-reference-file <manual-v3-extracted-text> `
  --output docs/migration/official-tree-symbol-candidates-<date>.json
```

The scanner does not edit either input tree or assign `path_mapping`. Reviewers
must inspect the actual function definitions and Kconfig/Makefile integration,
then validate stock identity using SHA-256 plus ELF section, address, and
extent. A name match, successful build, or upstream source similarity cannot
promote a driver. Keep missing or conflicting evidence as `UNKNOWN`/`HOLD`.

The separate [`audit_reconstruction_migration.py`](../../tools/migration/audit_reconstruction_migration.py)
is the authoritative readiness audit; it also remains fail-closed when the
official tree has no authenticated source revision or reviewed mappings.

## Function-level evidence freshness (MIG-004)

[`evidence-freshness-2026-11-29.json`](evidence-freshness-2026-11-29.json)
is a read-only freshness scan of the clean legacy snapshot at commit
`52d5f8deea2abed326e90fb27bd3d67700f29b4a` and the Docker engineering snapshot.
It examined 24 driver directories and 731 microtasks:

| Freshness | Microtasks |
|---|---:|
| `CURRENT` | 0 |
| `STALE` | 492 |
| `UNKNOWN` | 239 |

The report does not rewrite a historical gate, schedule execution, alter a
candidate, or promote a driver. `STALE` means a recorded byte hash, map,
Joern input, or source-tree identity conflicts with the selected current
inputs. `UNKNOWN` means an input is missing, the source copies differ, or the
current tool identity cannot be compared. Neither state means the historical
reconstruction itself failed. In particular, do not replay the 312 `STALE`
and 55 `UNKNOWN` `zte_tpd` microtasks automatically; review each affected
function and its evidence first, as required by MIG-005.

The auditor verifies evidence-file hashes, stock-module identity, the current
function-to-source mapping, strict Joern source-tree identity, and Joern's
locked release/archive plus runner, query, map, and Ghidra input hashes. The
other gate-tool versions still lack current comparators and therefore remain
`UNKNOWN` where that comparison is required. The report is a scheduling index,
not semantic, hardware, or release evidence.

Reproduce without modifying either input tree, choosing a new output path for
each preserved run:

```powershell
python tools/migration/audit_reconstruction_evidence_freshness.py `
  --legacy-root <clean-legacy-snapshot> `
  --engineering-root <docker-workspace>\engenharia `
  --output docs/migration/evidence-freshness-<date>.json
```

The destination must be outside both input roots. The tool refuses to
overwrite a report and never executes commands from evidence.

## gpio_keys_nubia runtime load check (2026-11-29)

The earlier target-binding report was a read-only snapshot. A later temporary device check is recorded in [gpio_keys_nubia-runtime-load-test-2026-11-29.json](reviews/gpio_keys_nubia-runtime-load-test-2026-11-29.json). The candidate SHA-256 was 71e0d676926830b9c108ef11172057405dfce9dee88d96717630d8381b035fdf; the staged stock rollback SHA-256 was 8cb89f5068195396a5db5fba1c51f2cf6056884dbb00f7ee8af5041ccd6f32b3.

The candidate was rejected by insmod with Exec format error. The MCP try/finally path reinserted the exact staged stock module and verified that gpio_keys_nubia was loaded, bound to gpio-keys_nubia, and GamekeyStatus remained readable as 0. No key was actuated and no sysfs value was written. The filtered kernel log contained no matching diagnostic.

The new read-only [audit_module_kmi_compatibility.py](../tools/migration/audit_module_kmi_compatibility.py) compares classic and extended CONFIG_MODVERSIONS entries without changing either .ko. Its Docker-produced report is [gpio_keys_nubia-kmi-comparison-2026-11-29.json](reviews/gpio_keys_nubia-kmi-comparison-2026-11-29.json): all 64 imported-symbol names are shared, but only 24 CRCs match and 40 differ, including module_layout (de6485ed candidate versus e976b219 stock). The candidate vermagic release component matches the running uname -r; that alone does not establish KMI compatibility. The CRC mismatch is the leading explanation for the load rejection, but remains an inference because no kernel diagnostic was captured.

Use this comparator as a pre-load screen:

~~~powershell
python tools/migration/audit_module_kmi_compatibility.py --candidate <candidate.ko> --reference <target-stock.ko> --candidate-label <candidate-identity> --reference-label <stock-identity> --output <new-report.json>
~~~

Exit code 2 means CRC or ELF identity incompatibility with the supplied reference; 3 means the evidence is incomplete or unknown; 0 means the candidate matches the supplied reference entries. A match is not proof of compatibility with an independently identified running kernel. Keep the result fail-closed and preserve every report.

Migration stays **HOLD**. The official extracted tree has no Module.symvers and its source provenance remains partial; the Docker STATUS.md still describes an older candidate hash. Obtain the authenticated build configuration and Module.symvers for the exact running kernel, then rebuild and compare before another device load attempt. Do not rewrite CRCs or force-load. No source, build rule, or module was copied into the official tree.

The read-only device observation [`device-kernel-config-kmi-observation-2026-11-29.json`](reviews/device-kernel-config-kmi-observation-2026-11-29.json) records `/proc/config.gz` identity and the running compiler/kernel details through the MCP. It confirms `CONFIG_MODVERSIONS=y` and `CONFIG_EXTENDED_MODVERSIONS=y`. This narrows the build requirements but does not provide exported symbol CRCs; the exact `Module.symvers` and matching source/build artifacts are still missing, so candidate rebuild and device loading remain **HOLD**.

## Batch KMI triage of the Docker candidate corpus (2026-11-29)

The batch report [docker-curated-module-kmi-triage-2026-11-29.json](reviews/docker-curated-module-kmi-triage-2026-11-29.json) compares all 24 curated Docker modules with same-named stock modules. The bound hash check in [docker-curated-map-hash-binding-2026-11-29.json](reviews/docker-curated-map-hash-binding-2026-11-29.json) confirms that all 24 candidate and stock hashes match their reconstruction maps. The KMI comparison found 24 incompatible references, zero matches, and zero unknown results. Every candidate reports module_layout CRC de6485ed; every stock reference reports e976b219. Only gpio_keys_nubia has been attempted on the phone; the other candidates were not loaded.

The read-only device inventory [device-stock-module-hash-audit-2026-11-29.json](reviews/device-stock-module-hash-audit-2026-11-29.json) confirms that 23 of the 24 local stock references have exactly matching files under /vendor_dlkm/lib/modules. The remaining zte_ramdisk_reboot module is loaded according to /proc/modules, but its .ko was not found at the checked vendor_dlkm path, so its installed-file hash remains unknown.

Run the corpus comparison before any device staging:

~~~powershell
python tools/migration/audit_curated_module_kmi_corpus.py --candidate-root <docker-curated-root> --reference-root <full-vendor-boot-stock-root> --output <new-report.json>
~~~

These results put all 24 candidates on **HOLD** for target loading. The repeated module_layout mismatch identifies a shared build-ABI problem in the Docker candidate set. The direct gpio_keys_nubia load rejection supports that diagnosis; it does not substitute for per-driver runtime evidence. Rebuild only after the exact running-kernel build configuration and matching KMI source are identified. No candidate source or build rule has been copied into the official kernel tree.

## Search for target Module.symvers (2026-11-29)

[`reviews/docker-module-symvers-provenance-search-2026-11-29.json`](reviews/docker-module-symvers-provenance-search-2026-11-29.json) records a read-only scan of the official kernel tree, Docker workspace, ROM repository, and userdebug ROM extraction. The official tree and ROM roots contain no `Module.symvers`. The Docker workspace contains 906 files named `Module.symvers`; only two include `module_layout`, and both are byte-identical (`sha256` `28083216e6811ec80cee75c23da0c33168eb1206e008cd2cc469fe4592f0ac83`) with CRC `de6485ed`, while the stock module's CRC is `e976b219`.

Those two files sit in old `ftmmod_target_release` cycles. Their `.config`, compiler identity, and release string match the device observations, but their `module_layout` CRC does not; the archived source path is unavailable or unreadable. Treating their names or toolchain metadata as proof of target provenance would be unsafe. No usable target `Module.symvers` was found, and all 24 Docker candidates remain **HOLD** until the authenticated build output/source is recovered.

The follow-up [Docker volume source identity audit](reviews/docker-volume-kmi-source-identity-audit-2026-11-29.json) identifies the hidden build inputs. The source and output volumes point to reconstructed repository commits `e1ea0289` and `3356b353`; the latter changes the kernel module loader and ZTE build integration. The device release suffix instead aligns with the public GKI commit `f1bdb13583da…`. All 18 `gpio_keys_nubia` build volumes reuse the same `Module.symvers` SHA-256 and the same incompatible `module_layout` CRC. A similarly named release header is not sufficient to establish the source revision or KMI.

The [prebuilt kheaders screen](reviews/kernel-prebuilt-kheaders-kmi-screen-2026-11-29.json) found only Android 16 `6.12.18` and Android 15 `6.6.66` `kheaders.ko` artifacts in the scanned folders. Their `module_layout` CRCs do not match stock, and no `6.12.23` artifact was found by filename. The device-side follow-up found `/system_dlkm/lib/modules/kheaders.ko`, matched its vermagic to the running release, extracted its embedded headers locally, and confirmed `module_layout` CRC `e976b219`; see [device kheaders analysis](reviews/device-kheaders-kmi-artifact-analysis-2026-11-29.json). The archive does not include `Module.symvers`, and its header comparison found 11 differences from the requested tree.

## Device-verified imported CRC corpus (2026-11-29)

[The audit report](reviews/device-verified-kmi-corpus-2026-11-29.json) compares the current Hub candidate `zte_tpd.ko` with symbol CRCs from stock modules whose local SHA-256 matches a hash collected from `/vendor/lib/modules` on the NX809J through the local MCP. Of 305 device module hashes, 224 match files in the local `full_vendor_boot` corpus exactly. Those files expose 2,559 unique imported symbol CRCs with no conflicts.

The candidate hash `05169eb97da2317d87b6921c946bd3970d3d111c4ba708a04378668a99d1e251` has the expected kernel release in `vermagic`, but only 81 of 160 covered CRCs match; 79 differ and `proc_remove` remains unknown. Its `module_layout` CRC is `de6485ed`, against the device-observed `e976b219`. Keep it on **HOLD**. Matching `vermagic` alone is insufficient.

This device-hash-filtered corpus is a verified subset of target KMI evidence, not a complete `Module.symvers`; it does not establish CRCs for symbols absent from the captured modules, prove semantic equivalence, or authorize loading. The audit script does not generate or rewrite `Module.symvers`.

Reproduce the comparison by saving the output of the local MCP root command `sha256sum /vendor/lib/modules/*.ko` to a local text file, then running:

~~~powershell
python tools/migration/audit_device_verified_kmi_corpus.py `
  --device-hashes <local-mcp-output.txt> `
  --reference-root <full-vendor-boot-stock-root> `
  --candidate <docker-curated-zte_tpd.ko> `
  --expected-candidate-sha256 05169eb97da2317d87b6921c946bd3970d3d111c4ba708a04378668a99d1e251 `
  --target-release 6.12.23-android16-5-gf1bdb13583da-ab13761046-4k `
  --output <new-report.json>
~~~

## Live touchscreen binding (2026-11-29)

[The device binding report](reviews/device-touch-driver-binding-2026-11-29.json) records the original passive binding observation. The live input `synaptics_tcm_touch` uses `synaptics_tcm_spi` inside `zte_tpd`.

[The stock SPI follow-up](reviews/zte-tpd-stock-spi-linkage-2026-11-29.json) matches both the installed file SHA-256 and the loaded module's GNU build ID note to the stock reference. The previously authorized eight-second trace has 182 Synaptics IRQ entries and 364 SPI messages submitted on `spi19.0`. Every one of the 182 entries had a following SPI submission within the 20 ms pairing window. The observed delays ranged from 7,188 to 356,980 ns. [The Trace Processor query](../../tools/migration/zte_tpd_spi_window.sql) produces these counts from the local trace and checks reported error and loss counters. The raw trace stays local.

The stock ELF relocations show `ztp_probe_work` calling `syna_dev_module_init`, which calls `syna_hw_interface_init` and registers the Synaptics SPI driver through `__spi_register_driver`. The checked Kbuild and Bazel rules in the extracted tree build `synaptics_tcm_ts` with the I²C source. Its core calls the I²C bus initializer, and the separate SPI wrapper has no call from that core initializer. Migration must account for the stock ZTE module composition and its registration path. The hardware gate for reconstructed code remains pending.

## Official GKI build 13761046

The local archive search documented above was limited to files already on disk. The [official Android GKI tag](https://android.googlesource.com/kernel/common/%2B/refs/tags/android16-6.12-2025-06_r8) links commit `f1bdb13583da85a47fcf1632a78ef52d6e6da651` to CI build `13761046`. Android CI supplied the build manifest, the ARM64 configuration, and `Module.symvers`. The CI configuration has the same SHA-256 as the NX809J's decompressed `/proc/config.gz` after newline normalization. The `module_layout` CRC is `e976b219`.

[The Docker comparison](reviews/aosp-gki-13761046-stock-kmi-2026-11-29.json) found 1,080 matching versioned import entries across 24 hash verified stock modules, with zero CRC conflicts among the shared symbols. The table covers all versioned imports in 14 modules, including the 28 in `zte_ir` and the 64 in `gpio_keys_nubia`. Ten modules still need vendor exports. The table covers 147 of 153 in `zte_tpd` and 31 of 32 in `zlog_common`. The 37 missing entries count occurrences across modules. The old Docker candidates still need to be rebuilt with verified inputs.

Reproduce the comparison with the pinned artifact and the existing stock inventory:

~~~powershell
python tools/migration/audit_gki_symvers_stock.py `
  --symvers <kernel_aarch64_Module.symvers> `
  --expected-symvers-sha256 f14c17901de899939c53745b7618dc3f73fdf0e93f5440e85d0c4fc216d83c1c `
  --stock-root <full_vendor_boot> `
  --inventory docs/migration/reviews/docker-curated-module-kmi-triage-2026-11-29.json
~~~

The tool emits JSON for every verified input set. Exit code 0 means full coverage, 2 means a CRC conflict, and 3 means missing coverage or incomplete input. Use the exact CI source, configuration, and symbol table when building modules. Compare each rebuilt module with its stock reference before considering a hardware test.

The [stock vendor export follow-up](reviews/gki-13761046-stock-vendor-export-evidence-2026-11-29.json) resolved the remaining 37 entries through nine declared module dependencies. Each provider's exported CRC word matches its consumer's recorded import. The GNU build ID notes of all nine loaded providers match the stock references. Six also have matching files at the checked `/vendor_dlkm` paths. For `zte_tpd` the providers are `panel_event_notifier`, `zlog_common`, and `kmparam`. The remaining `zlog_common` import comes from `zlog_exception`.

The combined reference covers all 1,117 versioned import entries across the 24 stock modules. This gives a baseline for checking rebuilt code and identifies which vendor providers must be included. Hardware validation and integration with the official vendor source still require separate evidence.

Reproduce the vendor comparison with `pyelftools==0.33` and the same stock checkout:

~~~powershell
python tools/migration/audit_stock_vendor_exports.py `
  --stock-root <full_vendor_boot> `
  --gap-report docs/migration/reviews/aosp-gki-13761046-stock-kmi-2026-11-29.json
~~~

### First GKI rebuild: zte_ir

The [offline build report](reviews/zte-ir-gki-13761046-offline-build-2026-11-29.json) records the first rebuilt `zte_ir.ko` from the exact GKI common source, CI configuration, and official symbol table. Kconfig preserved all checked options after the builder gained the ARM64 sysroot. The build completed in Docker with matching Android Clang, Rust, Bindgen, and Pahole. All 28 versioned imports match both the stock module and the official CI table, including `module_layout` `e976b219`.

The [tested pilot recipe](../../tools/migration/build_zte_ir_gki13761046.sh) expects the pinned source and staged module source under `/pilot`, the CI artifacts at `/ci`, the toolchains at `/tc` and `/official-tools`, and an empty `/export` directory for results. Its documented input hashes bind the assembly and C files to the result. The produced binary and the build logs remain in local storage.

The release string produced by this pilot differs from the NX809J's running release. BTF generation was skipped because the container lacked `vmlinux`. Both the stock reference and pilot lack a BTF section and a module signature trailer. Validation on the device and integration into the official vendor source tree remain pending.

### Stock zte_ir on the NX809J

The [device verification](reviews/zte-ir-device-stock-verification-2026-11-29.json) records a direct USB ADB test on the NX809J userdebug build. The installed file SHA-256 and the loaded GNU build ID note match the stock reference. The original driver owns `spi15.0`. Opening `/dev/zte_ir` in read-only mode raised the module reference count from 0 to 2. Closing it restored the count to 0. The Android infrared service reported an emitter and carrier frequencies of 30, 33, 36, 38, 40, and 56 kHz. Optical transmission still needs a separate measurement.

The pilot and stock binaries each carry 28 matching entries in both basic and extended module version sections. The eight checked ARM64 function entry type words also match. Their `vermagic` release prefixes differ, and the pinned GKI loader skips that prefix when the ELF has a basic `__versions` section. The controlled load and the recovery are recorded below. [GKI module version comparison](https://android.googlesource.com/kernel/common/+/f1bdb13583da85a47fcf1632a78ef52d6e6da651/kernel/module/version.c#96).

### zte_ir pilot load incident

During the controlled test, `rmmod` completed and the NX809J entered ZTE Memory Dump after `insmod` was invoked for the pilot. The reboot reason confirms a kernel panic. After boot, the stock SHA-256 and loaded build ID note matched the reference again. The original driver reclaimed `spi15.0`, `/dev/zte_ir` passed the open and close check with reference counts of 0, 2, and 0, and Android recognized the emitter. [Incident and recovery report](reviews/zte-ir-device-pilot-incident-2026-11-29.json).

The pilot ELF references empty `.data`, `.bss`, and `.codetag.alloc_tags` sections. Its file operations table also lacks the stock callback relocations. The partially corrupted kernel console preserves paging faults in the insertion window. The instruction that triggered the first fault remains unconfirmed. The tested pilot hash is on **HOLD**.

Run the [ARM64 storage relocation audit](../../tools/migration/audit_module_storage_relocations.py) before staging a rebuilt module. It uses `pyelftools==0.33` and exits with 2 for out-of-bounds references or 3 for unreadable or unsupported input.

~~~powershell
python tools/migration/audit_module_storage_relocations.py <rebuilt-module.ko>
~~~

The audit flags 34 invalid references in this pilot. It passed all 24 hash-verified stock modules from the reference inventory. Keep the CRC comparison and review initialized driver structs and file operations tables before another device test.
