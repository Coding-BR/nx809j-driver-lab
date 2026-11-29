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

The official tree currently has no `.git` metadata. Marker and matched-file
hashes help review individual observations but do not authenticate the full
tree. Migration therefore remains **HOLD** until the full source snapshot is
pinned and the per-driver source and build mappings are reviewed.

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
