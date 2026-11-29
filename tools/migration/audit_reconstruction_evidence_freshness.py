#!/usr/bin/env python3
"""Read-only freshness audit for legacy function-level reconstruction evidence.

The report is a scheduling aid, not a promotion gate. It never edits either
input tree and fails closed: missing or unbound evidence is UNKNOWN, not PASS.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any


RECON_REL = Path("kernel_development/drivers/reconstructed")
VALIDATION_REL = Path("reverse_engineering/validation/reconstructed")
PIPELINE_REL = Path("workspace_tools/reconstruction_pipeline")
ATTESTED_STATES = {
    "PASS",
    "EXACT_ATTESTED",
    "PROMOTED_OFFLINE_EXACT",
    "STATIC_VERIFIED",
}
SOURCE_SUFFIXES = {".c", ".h"}
SOURCE_TREE_EXCLUDED = {"tests", "validation", "build"}
TEXT_HASH_SUFFIXES = {".c", ".h", ".json", ".jsonl", ".md", ".py", ".sc", ".txt"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_normalized(path: Path) -> str:
    value = path.read_bytes()
    if path.suffix.lower() in {".c", ".h", ".json", ".jsonl", ".md", ".sc"}:
        value = value.replace(b"\r\n", b"\n")
    return hashlib.sha256(value).hexdigest()


def sha256_options(path: Path) -> set[str]:
    raw = sha256_file(path)
    if path.suffix.lower() not in TEXT_HASH_SUFFIXES:
        return {raw}
    return {raw, sha256_normalized(path)}


def load_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"expected a JSON object: {path}")
    return value


def git_head(root: Path) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=False,
        text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def display_path(path: Path, legacy: Path, engineering: Path | None) -> str:
    for label, root in (("legacy", legacy), ("engineering", engineering)):
        if root is not None and inside(path, root):
            return f"{label}:{path.resolve().relative_to(root.resolve()).as_posix()}"
    return "outside_inputs"


def resolve_recorded_path(
    value: str,
    legacy: Path,
    engineering: Path | None,
) -> list[Path]:
    """Resolve only within explicit input roots; never follow report paths elsewhere."""
    normalized = value.replace("\\", "/")
    win_path = PureWindowsPath(value)
    candidates: list[Path] = []
    roots = [legacy] + ([engineering] if engineering is not None else [])

    if win_path.is_absolute() or PurePosixPath(normalized).is_absolute():
        direct = Path(value)
        if any(inside(direct, root) for root in roots):
            candidates.append(direct)
    else:
        if normalized.startswith("engenharia/") and engineering is not None:
            candidates.append(engineering / PurePosixPath(normalized).relative_to("engenharia"))
        relative = Path(*PurePosixPath(normalized).parts)
        candidates.extend(root / relative for root in roots)

    unique: list[Path] = []
    seen: set[str] = set()
    for path in candidates:
        key = str(path.resolve()).casefold()
        if key not in seen and any(inside(path, root) for root in roots):
            seen.add(key)
            unique.append(path)
    return unique


def source_units(task: dict[str, Any]) -> list[str]:
    value = task.get("source_file")
    if not isinstance(value, str):
        return []
    return [item.strip() for item in re.split(r"\s*\+\s*", value) if item.strip()]


def driver_source_roots(
    legacy: Path,
    engineering: Path | None,
    driver: str,
) -> list[tuple[str, Path]]:
    roots: list[tuple[str, Path]] = []
    legacy_source = legacy / RECON_REL / driver
    if legacy_source.is_dir():
        roots.append(("legacy", legacy_source))
    if engineering is not None:
        docker_source = engineering / "curated" / driver
        if docker_source.is_dir():
            roots.append(("engineering", docker_source))
    return roots


def source_tree_sha256(root: Path) -> tuple[str | None, int]:
    paths = sorted(
        path
        for path in root.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SOURCE_SUFFIXES
        and not any(part in SOURCE_TREE_EXCLUDED for part in path.relative_to(root).parts)
    )
    if not paths:
        return None, 0
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256_normalized(path).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest(), len(paths)


def inventory_task_sources(
    task: dict[str, Any],
    roots: list[tuple[str, Path]],
) -> dict[str, Any]:
    records: dict[str, Any] = {}
    for unit in source_units(task):
        basename = PureWindowsPath(unit).name
        if not basename:
            continue
        matches = []
        for root_name, root in roots:
            path = root / basename
            if path.is_file():
                matches.append(
                    {
                        "root": root_name,
                        "path": f"{root_name}:{basename}",
                        "sha256": sha256_file(path),
                    }
                )
        records[unit] = {"available": bool(matches), "copies": matches}
    return records


def find_source_copies(
    recorded_path: str,
    roots: list[tuple[str, Path]],
) -> list[Path]:
    normalized = recorded_path.replace("\\", "/")
    relative = PurePosixPath(normalized)
    basename = relative.name
    if not basename:
        return []
    candidates: list[Path] = []
    for _, root in roots:
        direct = root / Path(*relative.parts)
        by_name = root / basename
        if direct.is_file():
            candidates.append(direct)
        if by_name.is_file() and by_name not in candidates:
            candidates.append(by_name)
    return candidates


def compare_embedded_inputs(
    payload: dict[str, Any],
    roots: list[tuple[str, Path]],
    current_source_trees: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[str]]:
    checks: list[dict[str, Any]] = []
    reasons: list[str] = []
    input_records = payload.get("inputs")
    if isinstance(input_records, list):
        for record in input_records:
            if not isinstance(record, dict):
                continue
            path_value = record.get("path")
            expected = record.get("sha256")
            if not isinstance(path_value, str) or not isinstance(expected, str):
                continue
            candidates = find_source_copies(path_value, roots)
            actual = [
                {"raw": sha256_file(path), "normalized": sha256_normalized(path)}
                for path in candidates
            ]
            matching = [expected.lower() in {value.lower() for value in item.values()} for item in actual]
            normalized_hashes = {item["normalized"].lower() for item in actual}
            if matching and all(matching):
                status = "CURRENT"
            elif any(matching) and len(normalized_hashes) == 1:
                status = "CURRENT"
            elif any(matching):
                status = "UNKNOWN"
                reasons.append(
                    f"source copies diverge across selected roots: {PureWindowsPath(path_value).name}"
                )
            elif actual:
                status = "STALE"
                reasons.append(f"recorded input changed: {PureWindowsPath(path_value).name}")
            else:
                status = "UNKNOWN"
                reasons.append(f"input not found in selected source roots: {PureWindowsPath(path_value).name}")
            checks.append(
                {
                    "kind": "source_input",
                    "path": PureWindowsPath(path_value).name,
                    "expected_sha256": expected.lower(),
                    "observed_sha256": actual,
                    "status": status,
                }
            )

    input_hashes = payload.get("input_hashes")
    if isinstance(input_hashes, dict) and isinstance(input_hashes.get("source_tree_sha256"), str):
        expected = input_hashes["source_tree_sha256"].lower()
        observed = [
            {"root": root_name, **record}
            for root_name, record in current_source_trees.items()
            if record.get("sha256")
        ]
        observed_hashes = {item["sha256"] for item in observed}
        if observed_hashes == {expected}:
            status = "CURRENT"
        elif expected in observed_hashes:
            status = "UNKNOWN"
            reasons.append("selected legacy and engineering source trees diverge")
        elif observed:
            status = "STALE"
            reasons.append("Joern source-tree hash differs from every selected current source tree")
        else:
            status = "UNKNOWN"
            reasons.append("no C/header source tree available for Joern freshness comparison")
        checks.append(
            {
                "kind": "source_tree",
                "expected_sha256": expected,
                "observed": observed,
                "status": status,
            }
        )
    return checks, reasons


def joern_input_paths(legacy: Path, driver: str) -> dict[str, Path]:
    base = legacy / PIPELINE_REL
    validation = legacy / VALIDATION_REL / driver / "offline_static" / "ghidra_stock"
    return {
        "runner": base / "run_joern_reconstruction_gate.py",
        "lock": base / "joern" / "joern.lock.json",
        "query": base / "joern" / "nx809j_cpg_inventory.sc",
        "call_profile": base / "joern" / "kernel_call_profile.json",
        "reconstruction_map": legacy / RECON_REL / driver / "reconstruction_map.json",
        "ghidra_functions": validation / "functions.jsonl",
        "ghidra_calls": validation / "calls.jsonl",
    }


def inspect_joern_inputs(
    payload: dict[str, Any],
    legacy: Path,
    driver: str,
) -> tuple[list[dict[str, Any]], list[str]]:
    expected_inputs = payload.get("input_hashes")
    if not isinstance(expected_inputs, dict):
        return [], ["Joern report has no input_hashes object"]
    paths = joern_input_paths(legacy, driver)
    checks: list[dict[str, Any]] = []
    reasons: list[str] = []
    for key, path in paths.items():
        expected_record = expected_inputs.get(key)
        if not isinstance(expected_record, dict) or not isinstance(expected_record.get("sha256"), str):
            checks.append({"kind": "joern_input", "name": key, "status": "UNKNOWN"})
            reasons.append(f"Joern input identity missing: {key}")
            continue
        expected = expected_record["sha256"].lower()
        if not path.is_file():
            checks.append({"kind": "joern_input", "name": key, "expected_sha256": expected, "status": "UNKNOWN"})
            reasons.append(f"current Joern input not found: {key}")
            continue
        observed = sha256_file(path)
        status = "CURRENT" if observed == expected else "STALE"
        if status == "STALE":
            reasons.append(f"Joern input changed: {key}")
        checks.append(
            {
                "kind": "joern_input",
                "name": key,
                "expected_sha256": expected,
                "observed_sha256": observed,
                "status": status,
            }
        )

    toolchain = payload.get("toolchain")
    lock_path = paths["lock"]
    if isinstance(toolchain, dict) and lock_path.is_file():
        try:
            lock = load_object(lock_path)
            expected_joern = {
                "joern_release": lock["project"]["release_tag"],
                "joern_source_commit": lock["project"]["source_commit"],
                "joern_archive_sha256": lock["distribution"]["sha256"],
                "java_major": lock["runtime"]["java_major"],
            }
            observed_joern = {
                "joern_release": toolchain.get("joern_release"),
                "joern_source_commit": toolchain.get("joern_source_commit"),
                "joern_archive_sha256": (
                    toolchain.get("joern_archive", {}).get("sha256")
                    if isinstance(toolchain.get("joern_archive"), dict)
                    else None
                ),
                "java_major": toolchain.get("java_major"),
            }
            status = "CURRENT" if expected_joern == observed_joern else "STALE"
            if status == "STALE":
                reasons.append("Joern tool identity differs from the current lock")
            checks.append(
                {
                    "kind": "tool_identity",
                    "tool": "joern",
                    "expected": expected_joern,
                    "observed": observed_joern,
                    "status": status,
                }
            )
        except (KeyError, OSError, ValueError, TypeError) as error:
            reasons.append(f"current Joern lock is unreadable: {type(error).__name__}")
            checks.append({"kind": "tool_identity", "tool": "joern", "status": "UNKNOWN"})
    else:
        reasons.append("Joern tool identity or current lock is missing")
        checks.append({"kind": "tool_identity", "tool": "joern", "status": "UNKNOWN"})
    return checks, reasons


def inspect_evidence(
    record: dict[str, Any],
    task: dict[str, Any],
    legacy: Path,
    engineering: Path | None,
    source_roots: list[tuple[str, Path]],
    current_source_trees: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    role = str(record.get("role", "unknown"))
    path_value = record.get("path")
    expected = str(record.get("sha256", "")).lower()
    result: dict[str, Any] = {
        "role": role,
        "recorded_path": str(path_value or ""),
        "expected_sha256": expected or None,
        "integrity": "UNKNOWN",
        "input_checks": [],
        "reasons": [],
    }
    if not isinstance(path_value, str) or not expected:
        result["reasons"].append("evidence reference lacks path or SHA-256")
        return result

    candidates = resolve_recorded_path(path_value, legacy, engineering)
    existing = [path for path in candidates if path.is_file()]
    matching = [path for path in existing if expected in sha256_options(path)]
    if matching:
        evidence_path = matching[0]
        result["resolved_path"] = display_path(evidence_path, legacy, engineering)
        result["observed_sha256"] = sha256_file(evidence_path)
        result["integrity"] = "CURRENT"
    elif existing:
        evidence_path = existing[0]
        result["resolved_path"] = display_path(evidence_path, legacy, engineering)
        result["observed_sha256"] = sha256_file(evidence_path)
        result["integrity"] = "STALE"
        result["reasons"].append("evidence bytes no longer match the attested SHA-256")
        return result
    else:
        result["reasons"].append("evidence file is missing from selected input roots")
        return result

    try:
        payload = load_object(evidence_path)
    except (OSError, ValueError, json.JSONDecodeError):
        result["reasons"].append("evidence is not readable JSON; input freshness is UNKNOWN")
        result["input_checks"].append({"kind": "evidence_payload", "status": "UNKNOWN"})
        return result

    driver = task.get("_driver")
    if isinstance(payload.get("driver"), str) and payload["driver"] != driver:
        result["input_checks"].append({"kind": "identity", "status": "STALE"})
        result["reasons"].append("evidence driver identity conflicts with its manifest")
    for key, expected_value in (
        ("stock_function", task.get("stock_function")),
        ("stock_entry", task.get("stock_entry")),
    ):
        observed = payload.get(key)
        if observed is not None and expected_value is not None and str(observed).lower() != str(expected_value).lower():
            result["input_checks"].append({"kind": "identity", "field": key, "status": "STALE"})
            result["reasons"].append(f"evidence {key} conflicts with the microtask")

    input_checks, input_reasons = compare_embedded_inputs(
        payload, source_roots, current_source_trees
    )
    result["input_checks"].extend(input_checks)
    result["reasons"].extend(input_reasons)
    has_current_source_binding = any(
        item.get("kind") in {"source_input", "source_tree"}
        and item.get("status") == "CURRENT"
        for item in input_checks
        if isinstance(item, dict)
    )
    if not has_current_source_binding:
        result["reasons"].append(
            "evidence has no source identity verified against an unambiguous current tree"
        )
        result["input_checks"].append({"kind": "source_identity", "status": "UNKNOWN"})
    if role == "joern":
        checks, reasons = inspect_joern_inputs(payload, legacy, str(driver))
        result["input_checks"].extend(checks)
        result["reasons"].extend(reasons)
    elif not any(
        key in payload
        for key in ("inputs", "input_hashes", "source_sha256", "driver_source_sha256", "candidate_source_sha256", "candidate", "source_tree")
    ):
        result["reasons"].append("evidence does not expose a verifiable source/input identity")
        result["input_checks"].append({"kind": "input_identity", "status": "UNKNOWN"})
    if not any(
        key in payload
        for key in ("toolchain", "tool_version", "pipeline_version", "docker_image_id", "compiler_version", "clang_revision")
    ):
        result["reasons"].append("evidence does not expose a verifiable tool identity")
        result["input_checks"].append({"kind": "tool_identity", "status": "UNKNOWN"})
    elif role != "joern":
        result["reasons"].append(
            "tool identity is present but has no current-version comparator in this auditor"
        )
        result["input_checks"].append({"kind": "tool_identity_comparison", "status": "UNKNOWN"})
    return result


def combine_statuses(statuses: list[str]) -> str:
    if "STALE" in statuses:
        return "STALE"
    if "UNKNOWN" in statuses or not statuses:
        return "UNKNOWN"
    return "CURRENT"


def required_gates(task: dict[str, Any]) -> set[str]:
    roles = task.get("required_evidence")
    if not isinstance(roles, list) or not all(isinstance(role, str) for role in roles):
        roles = ["compile", "kcfi", "test"]
    return set(roles)


def compact_evidence(evidence: dict[str, Any]) -> dict[str, Any]:
    statuses = [evidence.get("integrity", "UNKNOWN")]
    statuses.extend(
        item.get("status", "UNKNOWN")
        for item in evidence.get("input_checks", [])
        if isinstance(item, dict)
    )
    result = {
        "role": evidence.get("role", "unknown"),
        "integrity": evidence.get("integrity", "UNKNOWN"),
        "freshness": combine_statuses(statuses),
    }
    if evidence.get("integrity") != "CURRENT":
        result["path"] = evidence.get("recorded_path", "")
        if evidence.get("expected_sha256"):
            result["expected_sha256"] = evidence["expected_sha256"]
        if evidence.get("observed_sha256"):
            result["observed_sha256"] = evidence["observed_sha256"]
    stale_inputs = [
        {
            key: check[key]
            for key in ("kind", "name", "tool", "expected_sha256", "observed_sha256", "expected", "observed")
            if key in check
        }
        for check in evidence.get("input_checks", [])
        if isinstance(check, dict) and check.get("status") == "STALE"
    ]
    if stale_inputs:
        result["stale_inputs"] = stale_inputs
    return result


def compact_driver(driver: dict[str, Any]) -> dict[str, Any]:
    result = {key: value for key, value in driver.items() if key != "tasks"}
    tasks = []
    for task in driver.get("tasks", []):
        if not isinstance(task, dict):
            continue
        task_record = {
                key: task[key]
                for key in (
                    "task_id",
                    "stock_function",
                    "stock_entry",
                    "source_file",
                    "source_function",
                    "manifest_status",
                    "freshness",
                    "affected_gates_if_rerun",
                    "reasons",
                )
                if key in task
            }
        compact_evidence_records = [
            compact_evidence(item)
            for item in task.get("evidence", [])
            if isinstance(item, dict)
        ]
        task_record["evidence"] = compact_evidence_records
        task_record["evidence_freshness"] = {
            item["role"]: item["freshness"] for item in compact_evidence_records
        }
        tasks.append(task_record)
    result["tasks"] = tasks
    return result


def audit_driver(
    legacy: Path,
    engineering: Path | None,
    driver_dir: Path,
) -> dict[str, Any]:
    driver = driver_dir.name
    manifest_path = driver_dir / "MICROTASKS.json"
    map_path = driver_dir / "reconstruction_map.json"
    driver_result: dict[str, Any] = {
        "driver": driver,
        "manifest": f"legacy:{manifest_path.relative_to(legacy).as_posix()}",
        "manifest_sha256": sha256_file(manifest_path) if manifest_path.is_file() else None,
        "freshness": "UNKNOWN",
        "tasks": [],
        "reasons": [],
    }
    if not manifest_path.is_file():
        driver_result["reasons"].append("microtask manifest missing; function-level completeness is not measured")
        driver_result["task_count"] = 0
        return driver_result

    try:
        manifest = load_object(manifest_path)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        driver_result["reasons"].append(f"microtask manifest unreadable: {type(error).__name__}")
        driver_result["task_count"] = 0
        return driver_result

    tasks = manifest.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        driver_result["reasons"].append("microtask manifest has no task list")
        driver_result["task_count"] = 0
        return driver_result
    driver_result["attested_manifest_status"] = manifest.get("status", "UNKNOWN")
    driver_result["task_count"] = len(tasks)
    source_roots = driver_source_roots(legacy, engineering, driver)
    current_source_trees = {}
    for root_name, root in source_roots:
        tree_hash, file_count = source_tree_sha256(root)
        current_source_trees[root_name] = {
            "sha256": tree_hash,
            "file_count": file_count,
        }
    driver_result["source_snapshots"] = current_source_trees

    mapping: dict[tuple[str, str], dict[str, Any]] = {}
    if map_path.is_file():
        try:
            map_payload = load_object(map_path)
            mappings = map_payload.get("mappings", [])
            if isinstance(mappings, list):
                for item in mappings:
                    if isinstance(item, dict):
                        key = (str(item.get("stock_function", "")), str(item.get("stock_entry", "")).lower())
                        mapping[key] = item
            driver_result["reconstruction_map_sha256"] = sha256_file(map_path)
        except (OSError, ValueError, json.JSONDecodeError):
            driver_result["reasons"].append("reconstruction map unreadable")
    else:
        driver_result["reasons"].append("reconstruction map missing")

    expected_stock = str(manifest.get("stock", {}).get("sha256", "")).lower()
    stock_path = legacy / "reference_modules" / "stock" / f"{driver}.ko"
    map_stock = ""
    if map_path.is_file():
        try:
            map_stock = str(load_object(map_path).get("stock_sha256", "")).lower()
        except (OSError, ValueError, json.JSONDecodeError):
            map_stock = ""
    stock_status = "UNKNOWN"
    if expected_stock and stock_path.is_file():
        actual_stock = sha256_file(stock_path)
        stock_status = "CURRENT" if actual_stock == expected_stock else "STALE"
        if map_stock and map_stock != expected_stock:
            stock_status = "STALE"
            driver_result["reasons"].append("stock SHA-256 conflicts between microtask manifest and reconstruction map")
        driver_result["stock_identity"] = {
            "expected_sha256": expected_stock,
            "observed_sha256": actual_stock,
            "status": stock_status,
        }
    else:
        driver_result["stock_identity"] = {"status": "UNKNOWN"}
        driver_result["reasons"].append("stock module or manifest stock hash is unavailable")

    task_statuses: list[str] = []
    for original in tasks:
        if not isinstance(original, dict):
            driver_result["tasks"].append(
                {"task_id": None, "freshness": "UNKNOWN", "reasons": ["task entry is not an object"]}
            )
            task_statuses.append("UNKNOWN")
            continue
        task = dict(original)
        task["_driver"] = driver
        task_id = str(task.get("id", "unknown"))
        task_reasons: list[str] = []
        checks: list[str] = []
        affected_gates: set[str] = set()
        required = required_gates(task)
        manifest_task_status = str(task.get("status", "UNKNOWN"))
        if manifest_task_status not in ATTESTED_STATES and not manifest_task_status.startswith("PROMOTED_"):
            task_reasons.append(f"manifest task status is not an attested state: {manifest_task_status}")
            checks.append("UNKNOWN")
            affected_gates.update(required)

        key = (str(task.get("stock_function", "")), str(task.get("stock_entry", "")).lower())
        map_entry = mapping.get(key)
        if map_entry is None:
            task_reasons.append("current reconstruction map has no matching stock function and entry")
            checks.append("UNKNOWN")
            affected_gates.update(required)
        else:
            mapped_file = map_entry.get("source_file")
            mapped_function = map_entry.get("source_function")
            task_units = {PureWindowsPath(item).name for item in source_units(task)}
            if isinstance(mapped_file, str) and PureWindowsPath(mapped_file).name not in task_units:
                task_reasons.append("source file differs between microtask and reconstruction map")
                checks.append("STALE")
                affected_gates.update(required)
            if isinstance(mapped_function, str) and task.get("source_function") not in {None, mapped_function}:
                task_reasons.append("source function differs between microtask and reconstruction map")
                checks.append("STALE")
                affected_gates.update(required)

        source_inventory = inventory_task_sources(task, source_roots)
        if not source_inventory or any(not item["available"] for item in source_inventory.values()):
            task_reasons.append("one or more mapped candidate source files are unavailable in selected roots")
            checks.append("UNKNOWN")
            affected_gates.update(required)
        if stock_status == "STALE":
            task_reasons.append("stock module SHA-256 differs from the manifest; all stock-dependent gates need review")
            checks.append("STALE")
            affected_gates.update(required)
            affected_gates.add("stock_identity")
        elif stock_status == "UNKNOWN":
            checks.append("UNKNOWN")
            affected_gates.add("stock_identity")

        refs = task.get("evidence")
        if not isinstance(refs, list):
            refs = []
        evidence_results = [
            inspect_evidence(
                record,
                task,
                legacy,
                engineering,
                source_roots,
                current_source_trees,
            )
            for record in refs
            if isinstance(record, dict)
        ]
        present_roles = {item["role"] for item in evidence_results}
        for role in required:
            if role not in present_roles:
                task_reasons.append(f"required evidence role missing: {role}")
                checks.append("UNKNOWN")
                affected_gates.add(role)
        for evidence in evidence_results:
            task_reasons.extend(f"{evidence['role']}: {reason}" for reason in evidence["reasons"])
            evidence_statuses = [evidence["integrity"]]
            evidence_statuses.extend(
                item.get("status", "UNKNOWN")
                for item in evidence["input_checks"]
                if isinstance(item, dict)
            )
            status = combine_statuses(evidence_statuses)
            checks.append(status)
            if status != "CURRENT":
                affected_gates.add(evidence["role"])

        freshness = combine_statuses(checks)
        task_statuses.append(freshness)
        task_result = {
            "task_id": task_id,
            "stock_function": task.get("stock_function"),
            "stock_entry": task.get("stock_entry"),
            "source_file": task.get("source_file"),
            "source_function": task.get("source_function"),
            "manifest_status": manifest_task_status,
            "freshness": freshness,
            "affected_gates_if_rerun": sorted(affected_gates),
            "evidence": evidence_results,
            "reasons": sorted(set(task_reasons)),
        }
        driver_result["tasks"].append(task_result)
    driver_result["freshness"] = combine_statuses(task_statuses)
    affected_gate_counts: dict[str, int] = {}
    for task_result in driver_result["tasks"]:
        if task_result["freshness"] == "CURRENT":
            continue
        for gate in task_result["affected_gates_if_rerun"]:
            affected_gate_counts[gate] = affected_gate_counts.get(gate, 0) + 1
    driver_result["summary"] = {
        "current": task_statuses.count("CURRENT"),
        "stale": task_statuses.count("STALE"),
        "unknown": task_statuses.count("UNKNOWN"),
        "affected_gates": affected_gate_counts,
    }
    return driver_result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy-root", required=True, type=Path)
    parser.add_argument(
        "--engineering-root",
        type=Path,
        help="optional Docker engineering root containing curated/<driver>",
    )
    parser.add_argument("--output", required=True, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    legacy = args.legacy_root.resolve()
    engineering = args.engineering_root.resolve() if args.engineering_root else None
    output = args.output.resolve()
    if not (legacy / RECON_REL).is_dir():
        raise FileNotFoundError(f"missing reconstructed drivers under {legacy / RECON_REL}")
    if engineering is not None and not engineering.is_dir():
        raise FileNotFoundError(f"engineering root does not exist: {engineering}")
    roots = [legacy] + ([engineering] if engineering is not None else [])
    if any(output == root or inside(output, root) for root in roots):
        raise ValueError("output must be outside the legacy and engineering input trees")
    if output.exists():
        raise FileExistsError(f"refusing to overwrite existing report: {output}")

    driver_root = legacy / RECON_REL
    drivers = [
        audit_driver(legacy, engineering, path)
        for path in sorted(driver_root.iterdir(), key=lambda item: item.name)
        if path.is_dir()
    ]
    counts = {
        state.lower(): sum(item["freshness"] == state for item in drivers)
        for state in ("CURRENT", "STALE", "UNKNOWN")
    }
    task_counts = {
        state.lower(): sum(item.get("summary", {}).get(state.lower(), 0) for item in drivers)
        for state in ("CURRENT", "STALE", "UNKNOWN")
    }
    affected_gate_counts: dict[str, int] = {}
    for driver in drivers:
        for gate, count in driver.get("summary", {}).get("affected_gates", {}).items():
            affected_gate_counts[gate] = affected_gate_counts.get(gate, 0) + count
    payload = {
        "schema_version": "1.0",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "mode": "read_only_freshness_audit",
        "promotion_claim": False,
        "inputs": {
            "legacy_root_label": legacy.name,
            "legacy_git_head": git_head(legacy),
            "engineering_root_label": engineering.name if engineering else None,
        },
        "summary": {
            "driver_count": len(drivers),
            "drivers": counts,
            "microtasks": task_counts,
            "affected_gates": affected_gate_counts,
            "rule": "CURRENT means observed hashes and supported input identities match; missing or uncheckable inputs are UNKNOWN.",
        },
        "drivers": [compact_driver(driver) for driver in drivers],
        "limitations": [
            "This report does not prove semantic equivalence, hardware behavior, independent review, or readiness for integration.",
            "Only source and tool identities exposed by the recorded reports can be compared; unrepresented dependencies remain UNKNOWN.",
            "The current Joern lock is checked directly; other gate-tool versions remain UNKNOWN until their pinned comparators are added.",
            "A stale result preserves the historical evidence and only schedules affected gates for review.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
