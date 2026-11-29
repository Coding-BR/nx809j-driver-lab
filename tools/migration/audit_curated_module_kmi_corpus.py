#!/usr/bin/env python3
"""Batch KMI comparison for Docker-curated .ko files against stock modules."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_auditor(path: Path):
    spec = importlib.util.spec_from_file_location("module_kmi_auditor", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load auditor module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-root", required=True, type=Path)
    parser.add_argument("--reference-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    candidate_root = args.candidate_root.resolve()
    reference_root = args.reference_root.resolve()
    if not candidate_root.is_dir() or not reference_root.is_dir():
        parser.error("candidate-root and reference-root must be directories")
    if args.output.exists():
        parser.error(f"refusing to overwrite {args.output}")

    auditor_path = Path(__file__).with_name("audit_module_kmi_compatibility.py")
    auditor = load_auditor(auditor_path)
    candidate_paths = sorted(candidate_root.rglob("*.ko"))
    if not candidate_paths:
        parser.error("no candidate .ko files found")

    rows: list[dict[str, Any]] = []
    for candidate_path in candidate_paths:
        module_name = candidate_path.stem
        reference_path = reference_root / f"{module_name}.ko"
        candidate_label = candidate_path.relative_to(candidate_root).as_posix()
        reference_label = reference_path.name
        if not reference_path.is_file():
            rows.append({
                "module_name": module_name,
                "decision": "UNKNOWN",
                "candidate": {
                    "path": candidate_label,
                    "sha256": sha256_file(candidate_path),
                    "bytes": candidate_path.stat().st_size,
                },
                "reference": {"path": reference_label, "present": False},
                "reason": "matching stock .ko is missing from reference-root",
            })
            continue

        try:
            candidate = auditor.parse_module(candidate_path, candidate_label)
            reference = auditor.parse_module(reference_path, reference_label)
            comparison = auditor.audit(candidate, reference)
            rows.append({
                "module_name": module_name,
                "decision": comparison["decision"],
                "candidate": {
                    "path": candidate_label,
                    "sha256": candidate["sha256"],
                    "bytes": candidate["bytes"],
                    "vermagic": candidate["vermagic"],
                    "version_format": candidate["version_format"],
                    "version_entry_count": candidate["version_entry_count"],
                },
                "reference": {
                    "path": reference_label,
                    "sha256": reference["sha256"],
                    "bytes": reference["bytes"],
                    "vermagic": reference["vermagic"],
                    "version_format": reference["version_format"],
                    "version_entry_count": reference["version_entry_count"],
                },
                "comparison": comparison,
            })
        except (OSError, auditor.AuditError, ValueError) as exc:
            rows.append({
                "module_name": module_name,
                "decision": "UNKNOWN",
                "candidate": {
                    "path": candidate_label,
                    "sha256": sha256_file(candidate_path),
                    "bytes": candidate_path.stat().st_size,
                },
                "reference": {
                    "path": reference_label,
                    "present": reference_path.is_file(),
                    "sha256": sha256_file(reference_path) if reference_path.is_file() else None,
                },
                "reason": str(exc),
            })

    counts = {
        decision: sum(row["decision"] == decision for row in rows)
        for decision in (
            "MATCHES_REFERENCE_ABI",
            "INCOMPATIBLE_WITH_REFERENCE_ABI",
            "UNKNOWN",
        )
    }
    if counts["INCOMPATIBLE_WITH_REFERENCE_ABI"]:
        decision = "INCOMPATIBLE_CANDIDATES_PRESENT"
    elif counts["UNKNOWN"]:
        decision = "UNKNOWN_CANDIDATES_PRESENT"
    else:
        decision = "ALL_MATCH_REFERENCE_ABI"

    result = {
        "schema": "nx809j.curated-module-kmi-triage.v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "decision": decision,
        "candidate_root_label": "Docker engenharia/curated",
        "reference_root_label": "legacy reference_modules/full_vendor_boot",
        "tools": {
            "name": "audit_curated_module_kmi_corpus.py",
            "version": "1.0.0",
            "source_sha256": sha256_file(Path(__file__)),
            "single_module_auditor": {
                "path": "tools/migration/audit_module_kmi_compatibility.py",
                "source_sha256": sha256_file(auditor_path),
            },
        },
        "summary": {
            "candidate_count": len(rows),
            "paired_count": sum(row.get("reference", {}).get("present", True) for row in rows),
            "matches_reference_abi": counts["MATCHES_REFERENCE_ABI"],
            "incompatible_with_reference_abi": counts["INCOMPATIBLE_WITH_REFERENCE_ABI"],
            "unknown": counts["UNKNOWN"],
        },
        "scope": (
            "Read-only comparison of each curated module's ELF identity and modversion CRCs "
            "against the same-named full_vendor_boot stock .ko. A match is only agreement "
            "with that supplied stock artifact; it does not prove compatibility with an "
            "independently identified running kernel or semantic equivalence."
        ),
        "modules": rows,
    }
    encoded = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(encoded, encoding="utf-8")
    print(json.dumps({"decision": decision, **result["summary"], "output": args.output.name}, indent=2))
    return 2 if counts["INCOMPATIBLE_WITH_REFERENCE_ABI"] else 3 if counts["UNKNOWN"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
