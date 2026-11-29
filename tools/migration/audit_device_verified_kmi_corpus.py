#!/usr/bin/env python3
"""Compare a candidate module with CRCs observed in hash-verified device stock modules."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import struct
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
MODULE_NAME_RE = re.compile(r"^[A-Za-z0-9_.+-]{1,120}\.ko$")
MAX_HASH_RECORDS = 2048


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


def read_device_hashes(path: Path) -> list[dict[str, str]]:
    records: dict[str, dict[str, str]] = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            raise ValueError(f"{path}:{line_number}: expected sha256sum output")
        digest, remote_path = parts
        remote_path = remote_path.strip()
        if remote_path.startswith("*"):
            remote_path = remote_path[1:]
        if not SHA256_RE.fullmatch(digest):
            raise ValueError(f"{path}:{line_number}: invalid SHA-256")
        if not remote_path.startswith("/vendor/lib/modules/"):
            raise ValueError(f"{path}:{line_number}: path is outside /vendor/lib/modules")
        name = PurePosixPath(remote_path).name
        if not MODULE_NAME_RE.fullmatch(name):
            raise ValueError(f"{path}:{line_number}: unexpected module filename")
        record = {"name": name, "path": remote_path, "sha256": digest}
        previous = records.get(remote_path)
        if previous and previous != record:
            raise ValueError(f"{path}:{line_number}: conflicting hash for {remote_path}")
        records[remote_path] = record
        if len(records) > MAX_HASH_RECORDS:
            raise ValueError(f"{path}: more than {MAX_HASH_RECORDS} module records")
    if not records:
        raise ValueError(f"{path}: no module hashes found")
    return sorted(records.values(), key=lambda row: row["path"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device-hashes", required=True, type=Path,
                        help="text output of MCP command sha256sum /vendor/lib/modules/*.ko")
    parser.add_argument("--reference-root", required=True, type=Path,
                        help="local stock module corpus, for example full_vendor_boot")
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--candidate-label", default=None)
    parser.add_argument("--expected-candidate-sha256", default=None)
    parser.add_argument("--target-release", default=None)
    parser.add_argument("--device-output-sha256", default=None,
                        help="OutputSha256 returned by run_nx809j_root_command")
    parser.add_argument("--device-collected-at", default=None,
                        help="executedAt returned by run_nx809j_root_command")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    reference_root = args.reference_root.resolve()
    if not reference_root.is_dir() or not args.candidate.is_file():
        parser.error("reference-root must be a directory and candidate must be a file")
    if args.output.exists():
        parser.error(f"refusing to overwrite {args.output}")
    if args.expected_candidate_sha256 and not SHA256_RE.fullmatch(args.expected_candidate_sha256):
        parser.error("expected-candidate-sha256 must be lowercase hexadecimal SHA-256")
    if args.device_output_sha256 and not SHA256_RE.fullmatch(args.device_output_sha256):
        parser.error("device-output-sha256 must be lowercase hexadecimal SHA-256")

    auditor_path = Path(__file__).with_name("audit_module_kmi_compatibility.py")
    auditor = load_auditor(auditor_path)
    device_hashes = read_device_hashes(args.device_hashes)

    candidate_label = args.candidate_label or args.candidate.name
    try:
        candidate = auditor.parse_module(args.candidate, candidate_label)
    except (OSError, auditor.AuditError, ValueError, struct.error) as exc:
        parser.error(f"cannot parse candidate: {exc}")
    if args.expected_candidate_sha256 and candidate["sha256"] != args.expected_candidate_sha256:
        parser.error("candidate SHA-256 does not match expected-candidate-sha256")

    reference_by_name: dict[str, list[tuple[str, Path]]] = defaultdict(list)
    for path in sorted(reference_root.rglob("*.ko")):
        reference_by_name[path.name].append((sha256_file(path), path))

    verified: dict[str, dict[str, Any]] = {}
    missing_reference: list[dict[str, str]] = []
    hash_mismatches: list[dict[str, Any]] = []
    for device_record in device_hashes:
        candidates = reference_by_name.get(device_record["name"], [])
        exact = [(digest, path) for digest, path in candidates if digest == device_record["sha256"]]
        if not exact:
            if candidates:
                hash_mismatches.append({
                    "name": device_record["name"],
                    "device_sha256": device_record["sha256"],
                    "local_sha256": sorted({digest for digest, _ in candidates}),
                })
            else:
                missing_reference.append({
                    "name": device_record["name"],
                    "device_sha256": device_record["sha256"],
                })
            continue
        digest, path = exact[0]
        try:
            parsed = auditor.parse_module(path, path.relative_to(reference_root).as_posix())
        except (OSError, auditor.AuditError, ValueError, struct.error) as exc:
            missing_reference.append({
                "name": device_record["name"],
                "device_sha256": device_record["sha256"],
                "reason": f"exact file found but ELF parse failed: {exc}",
            })
            continue
        verified[device_record["name"]] = {
            "device_path": device_record["path"],
            "sha256": digest,
            "local_path": path.relative_to(reference_root).as_posix(),
            "parsed": parsed,
        }

    crc_sources: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    modules_without_versions: list[str] = []
    for name, row in verified.items():
        versions = row["parsed"]["versions"]
        if not versions:
            modules_without_versions.append(name)
        for symbol, crc in versions.items():
            crc_sources[symbol][crc].append(name)

    target_crcs = {
        symbol: next(iter(crcs))
        for symbol, crcs in crc_sources.items()
        if len(crcs) == 1
    }
    conflicts = {
        symbol: {crc: sorted(names) for crc, names in crcs.items()}
        for symbol, crcs in crc_sources.items()
        if len(crcs) > 1
    }

    comparisons: list[dict[str, Any]] = []
    for symbol, candidate_crc in sorted(candidate["versions"].items()):
        crcs = crc_sources.get(symbol, {})
        target_crc = target_crcs.get(symbol)
        if len(crcs) > 1:
            result = "CONFLICT"
        elif target_crc is None:
            result = "UNKNOWN"
        elif candidate_crc == target_crc:
            result = "MATCH"
        else:
            result = "MISMATCH"
        comparisons.append({
            "symbol": symbol,
            "candidate_crc": candidate_crc,
            "device_crc": target_crc,
            "result": result,
            "device_crc_source_count": len(crcs.get(target_crc, [])) if target_crc else 0,
            "device_crc_source_sample": sorted(crcs.get(target_crc, []))[:3] if target_crc else [],
        })

    counts = {
        result: sum(row["result"] == result for row in comparisons)
        for result in ("MATCH", "MISMATCH", "UNKNOWN", "CONFLICT")
    }
    if counts["MISMATCH"] or counts["CONFLICT"]:
        decision = "INCOMPATIBLE_WITH_DEVICE_VERIFIED_CRC_CORPUS"
    elif counts["UNKNOWN"]:
        decision = "INCOMPLETE_DEVICE_CRC_COVERAGE"
    else:
        decision = "MATCHES_DEVICE_OBSERVED_CRC_CORPUS_ONLY"

    candidate_layout = candidate["versions"].get("module_layout")
    device_layout = target_crcs.get("module_layout")
    candidate_only_from_stock = None
    stock_tpd = verified.get("zte_tpd.ko")
    if stock_tpd:
        stock_tpd_versions = stock_tpd["parsed"]["versions"]
        candidate_only_from_stock = sorted(candidate["versions"].keys() - stock_tpd_versions.keys())

    result = {
        "schema": "nx809j.device-verified-kmi-corpus-audit.v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "decision": decision,
        "tool": {
            "name": "audit_device_verified_kmi_corpus.py",
            "version": "1.0.0",
            "source_sha256": sha256_file(Path(__file__)),
            "module_parser": {
                "path": "tools/migration/audit_module_kmi_compatibility.py",
                "source_sha256": sha256_file(auditor_path),
            },
        },
        "device_hash_inventory": {
            "model": "NX809J",
            "source_directory": "/vendor/lib/modules",
            "method": "sha256sum through local MCP root-command allowlist",
            "command_output_sha256": args.device_output_sha256,
            "collected_at": args.device_collected_at,
            "module_count": len(device_hashes),
            "files": device_hashes,
        },
        "reference_corpus": {
            "label": "local full_vendor_boot stock corpus",
            "local_module_count": sum(len(paths) for paths in reference_by_name.values()),
            "same_name_count": sum(record["name"] in reference_by_name for record in device_hashes),
            "exact_device_hash_matches": len(verified),
            "same_name_hash_mismatches": hash_mismatches,
            "device_modules_without_local_exact_copy": missing_reference,
            "modules_without_modversion_records": sorted(modules_without_versions),
            "verified_modules": [
                {key: value for key, value in row.items() if key != "parsed"}
                for _, row in sorted(verified.items())
            ],
            "unique_imported_symbol_crc_count": len(target_crcs),
            "crc_conflicts": conflicts,
        },
        "candidate": {
            "path_label": candidate_label,
            "sha256": candidate["sha256"],
            "bytes": candidate["bytes"],
            "module_name": candidate["module_name"],
            "vermagic": candidate["vermagic"],
            "version_format": candidate["version_format"],
            "version_entry_count": candidate["version_entry_count"],
            "target_release_matches": (
                args.target_release is None
                or (candidate["vermagic"] or "").split(" ", 1)[0] == args.target_release
            ),
            "module_layout_crc": candidate_layout,
            "device_observed_module_layout_crc": device_layout,
            "module_layout_matches": candidate_layout is not None and candidate_layout == device_layout,
            "candidate_symbols_absent_from_stock_zte_tpd": candidate_only_from_stock,
        },
        "comparison_summary": {
            "candidate_import_count": len(comparisons),
            "device_crc_available": counts["MATCH"] + counts["MISMATCH"],
            "crc_matches": counts["MATCH"],
            "crc_mismatches": counts["MISMATCH"],
            "unknown": counts["UNKNOWN"],
            "conflicts": counts["CONFLICT"],
        },
        "candidate_import_comparisons": comparisons,
        "scope": (
            "Device CRCs are imported-symbol CRCs observed in local stock .ko files only after their "
            "SHA-256 matched files currently present under the device's /vendor/lib/modules. This is "
            "a verified subset of target KMI evidence, not a full Module.symvers. A match does not "
            "prove source equivalence, function semantics, or physical behavior."
        ),
        "limitations": [
            "The inventory hashes device files; it does not prove every listed module is currently loaded.",
            "A candidate symbol absent from the verified corpus remains UNKNOWN rather than being assigned a guessed CRC.",
            "No Module.symvers is generated by this tool, and no candidate is loaded or modified.",
        ],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"decision": decision, **result["comparison_summary"],
                      "exact_device_hash_modules": len(verified), "output": args.output.name}, indent=2))
    return 2 if counts["MISMATCH"] or counts["CONFLICT"] else 3 if counts["UNKNOWN"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
