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

## Follow-up check

Before adding code, inspect the existing reconstruction scripts for dependency-aware invalidation by artifact hash, tool version, and function dependencies. Add only a missing index or rule; do not duplicate the existing function maps, evidence store, or gate history.

No DAS package, dataset, prompt, model, or evaluator is added by this decision.

## Sources

- [DAS repository, reviewed at the pinned revision](https://github.com/ZhikaiXu24/DAS/tree/24fa88b3eee004f0926b978717ba4a716f79661a)
- [DAS core implementation status](https://github.com/ZhikaiXu24/DAS/blob/24fa88b3eee004f0926b978717ba4a716f79661a/DAS/README.md)
- [DAS-Bench scope and evaluator](https://github.com/ZhikaiXu24/DAS/blob/24fa88b3eee004f0926b978717ba4a716f79661a/DAS-Bench/README.md)
- [DAS paper, arXiv:2608.18034](https://arxiv.org/abs/2608.18034)
- [DAS repository license](https://github.com/ZhikaiXu24/DAS/blob/24fa88b3eee004f0926b978717ba4a716f79661a/LICENSE)
