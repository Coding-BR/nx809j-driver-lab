# DAS assessment for NX809J Driver Lab

**Decision date:** 2026-11-29
**DAS revision reviewed:** `ZhikaiXu24/DAS` `main` at `24fa88b3eee004f0926b978717ba4a716f79661a`
**Decision:** Reuse selected organization principles; do not add DAS as a runtime or source dependency.

## What was reviewed

DAS targets publication-oriented academic survey generation. The public repository contains DAS-Bench and its survey-evaluation tooling. The `DAS/README.md` says the core method and generation pipeline are still to be released. DAS-Bench evaluates survey manuscripts and its workflow uses PDF extraction plus an OpenAI-compatible judge. The repository is Apache-2.0 licensed.

That code does not implement kernel analysis, ELF/function evidence, Kbuild integration, or driver-equivalence gates. Its evaluator scores cannot be transferred to reconstructed drivers.

## Principles worth reusing

| DAS principle | NX809J representation | Rule for future work |
|---|---|---|
| Shared, versioned state | Stock artifact manifest, module/function maps, evidence records, gate decisions | Key each observation to the stock SHA-256 and a stable function locator. Store tool/version, input hash, output hash, and evidence references. |
| Hierarchical organization | `driver → function → run → evidence → gate → review` | Keep function scope explicit. Do not introduce a second taxonomy alongside the existing reconstruction maps. |
| Evidence attached to claims | Signed `submit_discovery` and evidence references in the Hub | Every technical claim must resolve to evidence for the same artifact and function. A hypothesis remains a hypothesis. |
| Scoped review and repair | Per-function reconstruction microtasks and gate history | When an input, dependency, or tool version changes, identify affected functions and rerun only their dependent gates. Preserve previous results as history. |
| Deterministic validation | Existing O0–O10 driver gates and `PASS/FAIL/UNKNOWN` policy | Keep structural checks separate from behavioral, independent-review, and hardware evidence. `UNKNOWN` never promotes a driver. |

## Project boundaries to preserve

- `nx809j-driver-lab`: Hub, read-only site, provenance records, migration audits, and the pinned toolchain manifest.
- `nx809j-driver-lab-mcp`: workstation-side ADB/root operations, allowlisted command execution, signing, and publication to the Hub.
- Legacy driver maps and evidence: read-only inputs imported as metadata with their source snapshot and hashes.
- `NX809J_Android16_kernel(6.12.23)`: target source snapshot; remain read-only until its identity and each destination/build mapping are reviewed.
- `tools/rea` and `tools/reagent`: separate, version-pinned analysis and candidate-generation lanes; keep their outputs linked by artifact hash and evidence ID.

## Follow-up audit: evidence freshness and invalidation

The read-only audit used the clean legacy snapshot at commit
`52d5f8deea2abed326e90fb27bd3d67700f29b4a`. It inspected the attestation,
microtask verification, inventory, Joern gate, and canonical build paths. No
tests or builds were run, and neither the legacy source nor the official kernel
tree was changed.

### Controls already present

- Microtask evidence records SHA-256 references to build, KCFI, direct-test,
  and optional Joern reports. `verify_driver_microtasks.py` checks that each
  referenced evidence file still matches its recorded hash. Its Git-index mode
  validates staged blobs.
- Direct-test eligibility is bound to the current source-file SHA-256.
- Strict Joern reports carry the locked release, source commit, archive hash,
  Java major version, lock/query/profile/Ghidra input hashes, and a normalized
  C/header source-tree hash. The consumer requires the current source-tree
  hash to match.
- The canonical build report records the target-manifest hash, observed Docker
  image ID, toolchain revision, source-tree hashes, and candidate-module hash.
- Re-attestation can clear old task evidence and report demoted passes; the
  scoped `--function` plus `--preserve-unselected` mode supports function-level
  checkpoints.

### Gaps that affect efficiency or freshness

- The microtask verifier checks that recorded evidence bytes have not changed;
  it does not compare every report's tool, query, source-map, stock-module, and
  dependency identities with the currently selected inputs. A historical
  `PASS` therefore needs a separate freshness decision when those inputs
  change; the evidence itself must remain preserved as history.
- Joern freshness is conservatively bound to the complete C/header tree. A
  change to an unrelated translation unit can make an otherwise relevant
  function report ineligible, even when the changed file is outside that
  function's dependency closure.
- Scoped re-attestation is an operator choice, not an automatic dependency
  invalidator. Preserving unselected functions is safe only after determining
  that the changed input cannot affect them.
- Existing reports provide function maps and call information, but this audit
  did not find one canonical freshness index that joins function identity,
  source/header dependencies, stock identity, tool/query locks, and gate
  history into a single current/stale/unknown result.

### Recommended next implementation

Add a read-only freshness auditor, without modifying legacy or official source
trees. For each `driver/function@stock_entry`, it should emit:

1. Exact stock artifact SHA-256 and stable function identity.
2. Candidate source path/hash plus relevant transitive helper, header, macro,
   and build-rule dependencies.
3. Tool and query identities, including pinned release/commit/archive hashes.
4. Evidence path/hash and the input identity recorded by each gate.
5. `CURRENT`, `STALE`, or `UNKNOWN`, with explicit reasons and the smallest
   gates that need rerunning.

The auditor must be append-only with respect to prior attestations, fail closed
on missing dependency information, and distinguish a technically stale result
from a failed historical result. Until function-level dependency closure is
proven, retain the current whole-tree Joern check as the safe fallback. A
freshness report may classify evidence as stale, but it must not rewrite the
historical microtask state or treat that classification as a failed gate.

This confirms that DAS's scoped-invalidation idea is useful as a freshness
index and scheduler policy, not as a replacement for the project's evidence
store, function map, or deterministic gates. The implementation should be
small and read-only first, then integrated only after its output is reviewed.

## Read-only implementation result

The first implementation is
`tools/migration/audit_reconstruction_evidence_freshness.py`. It reads the
legacy microtask manifests, stock module hashes, reconstruction maps, linked
evidence, and the optional Docker engineering snapshot. Its report is
`docs/migration/evidence-freshness-2026-11-29.json`.

The run covered 24 driver directories and 731 microtasks: 0 `CURRENT`, 492
`STALE`, and 239 `UNKNOWN`. For `zte_tpd`, 312 are stale and 55
unknown. These are freshness states, not new gate verdicts. The tool preserves
all historical manifest values and performs no scheduling, source edit,
build, test, or promotion. It checks Joern against the current pinned lock and
identifies byte, map, source-tree, and runner conflicts. Other gate-tool
comparators and any dependency not represented by report inputs remain
`UNKNOWN`.

This is a first MIG-004/MIG-005 support artifact, not completion of their
acceptance criteria: the report requires per-function review before reruns,
and the regression suite has not been run. The older preliminary scan outputs
were discarded; the report linked above was generated after making source-root
ambiguity fail closed.

No DAS package, dataset, prompt, model, or evaluator is added by this decision.

## Sources

- [DAS repository, reviewed at the pinned revision](https://github.com/ZhikaiXu24/DAS/tree/24fa88b3eee004f0926b978717ba4a716f79661a)
- [DAS core implementation status](https://github.com/ZhikaiXu24/DAS/blob/24fa88b3eee004f0926b978717ba4a716f79661a/DAS/README.md)
- [DAS-Bench scope and evaluator](https://github.com/ZhikaiXu24/DAS/blob/24fa88b3eee004f0926b978717ba4a716f79661a/DAS-Bench/README.md)
- [DAS paper, arXiv:2608.18034](https://arxiv.org/abs/2608.18034)
- [DAS repository license](https://github.com/ZhikaiXu24/DAS/blob/24fa88b3eee004f0926b978717ba4a716f79661a/LICENSE)
