#!/usr/bin/env python3
"""Read-only audit of the legacy reconstruction export against the official tree.

The script writes only the caller-selected report outside both input trees. It
does not copy, edit, build, or delete source files in either tree.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


SOURCE_SUFFIXES = {".c", ".h", ".s"}
RECON_REL = Path("kernel_development/drivers/reconstructed")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git(root: Path, *args: str, binary: bool = False) -> str | bytes | None:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        return None
    return result.stdout if binary else result.stdout.decode("utf-8", "replace").strip()


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path.name}")
    return value


def git_blob(root: Path, ref: str, relative: Path) -> str | None:
    value = git(root, "rev-parse", f"{ref}:{relative.as_posix()}")
    return value if isinstance(value, str) and value else None


def git_worktree_blob(root: Path, relative: Path) -> str | None:
    value = git(root, "hash-object", "--", relative.as_posix())
    return value if isinstance(value, str) and value else None


def worktree_paths(root: Path) -> list[str]:
    raw = git(root, "status", "--porcelain=v1", "--untracked-files=all", "-z", binary=True)
    if not isinstance(raw, bytes):
        return []
    paths: list[str] = []
    for entry in raw.split(b"\0"):
        if len(entry) < 4:
            continue
        name = entry[3:].decode("utf-8", "surrogateescape").replace("\\", "/")
        if name:
            paths.append(name)
    return paths


def tree_inventory(root: Path) -> dict[str, Any]:
    file_hashes: dict[str, str] = {}
    records: list[tuple[str, str]] = []
    file_count = source_count = module_count = 0
    total_bytes = 0

    for directory, subdirs, files in os.walk(root, followlinks=False):
        base = Path(directory)
        subdirs[:] = sorted(name for name in subdirs if not (base / name).is_symlink())
        for name in sorted(files):
            path = base / name
            relative = path.relative_to(root).as_posix()
            if path.is_symlink():
                target = os.readlink(path)
                marker = hashlib.sha256(target.encode("utf-8", "surrogateescape")).hexdigest()
                records.append((relative, f"symlink:{marker}"))
                continue
            if not path.is_file():
                continue
            digest = sha256_file(path)
            size = path.stat().st_size
            file_hashes[relative] = digest
            records.append((relative, digest))
            file_count += 1
            total_bytes += size
            if path.suffix.lower() in SOURCE_SUFFIXES:
                source_count += 1
            if path.suffix.lower() == ".ko":
                module_count += 1

    tree_digest = hashlib.sha256()
    for relative, digest in sorted(records):
        tree_digest.update(relative.encode("utf-8", "surrogateescape"))
        tree_digest.update(b"\0")
        tree_digest.update(digest.encode("ascii"))
        tree_digest.update(b"\n")

    return {
        "file_count": file_count,
        "source_file_count": source_count,
        "module_file_count": module_count,
        "total_bytes": total_bytes,
        "tree_sha256": tree_digest.hexdigest(),
        "file_hashes": file_hashes,
    }


def sha256sum_index(path: Path) -> dict[str, str]:
    index: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split(maxsplit=1)
        if len(parts) != 2:
            continue
        digest, relative = parts
        index[relative.lstrip("* ").replace("\\", "/")] = digest.lower()
    return index


def input_file_record(root: Path, relative: str | None) -> dict[str, Any] | None:
    if not relative:
        return None
    path = root / Path(relative)
    if not path.is_file():
        return {"path": relative.replace("\\", "/"), "exists": False}
    return {
        "path": relative.replace("\\", "/"),
        "exists": True,
        "size": path.stat().st_size,
        "sha256": sha256_file(path),
    }


def output_is_outside_inputs(output: Path, inputs: list[Path]) -> bool:
    output = output.resolve()
    for root in inputs:
        resolved = root.resolve()
        if output == resolved or resolved in output.parents:
            return False
    return True


def build_report(legacy: Path, official: Path) -> dict[str, Any]:
    status_path = legacy / "STATUS_MANIFEST.json"
    full_manifest_path = legacy / "reference_modules/FULL_VENDOR_BOOT_MANIFEST.json"
    checksums_path = legacy / "reference_modules/SHA256SUMS"
    if not status_path.is_file() or not full_manifest_path.is_file() or not checksums_path.is_file():
        raise FileNotFoundError("Legacy status, full-vendor manifest, or SHA256SUMS is missing.")

    status_manifest = load_json(status_path)
    full_manifest = load_json(full_manifest_path)
    checksums = sha256sum_index(checksums_path)
    recon_root = legacy / RECON_REL
    if not recon_root.is_dir():
        raise FileNotFoundError(f"Missing reconstructed-driver export: {RECON_REL}")

    branch = git(legacy, "branch", "--show-current")
    head = git(legacy, "rev-parse", "HEAD")
    origin = git(legacy, "remote", "get-url", "origin")
    upstream = git(legacy, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
    upstream_commit = git(legacy, "rev-parse", "@{upstream}")
    ahead_behind = git(legacy, "rev-list", "--left-right", "--count", "HEAD...@{upstream}")
    ahead, behind = (0, 0)
    if isinstance(ahead_behind, str):
        fields = ahead_behind.split()
        if len(fields) == 2:
            ahead, behind = int(fields[0]), int(fields[1])

    dirty_paths = worktree_paths(legacy)
    dirty_under_recon = [
        path for path in dirty_paths
        if path.startswith(RECON_REL.as_posix() + "/")
    ]

    static_audit_rel = status_manifest.get("latest_static_build_audit", {}).get("path")
    offline_audit_rel = status_manifest.get("authoritative_audit")
    provenance_inputs = {
        "status_manifest": input_file_record(legacy, "STATUS_MANIFEST.json"),
        "full_vendor_boot_manifest": input_file_record(
            legacy, "reference_modules/FULL_VENDOR_BOOT_MANIFEST.json"
        ),
        "sha256sums": input_file_record(legacy, "reference_modules/SHA256SUMS"),
        "authoritative_offline_audit": input_file_record(legacy, offline_audit_rel),
        "latest_static_build_audit": input_file_record(legacy, static_audit_rel),
    }

    full_entries = full_manifest.get("entries", [])
    full_by_sha: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for entry in full_entries:
        digest = str(entry.get("sha256", "")).lower()
        if digest:
            full_by_sha[digest].append(entry)

    status_drivers = status_manifest.get("drivers", {})
    static_summary = status_manifest.get("latest_static_build_audit", {})
    status_counts = Counter(
        str(value.get("status", "UNKNOWN"))
        for value in status_drivers.values()
        if isinstance(value, dict)
    )
    dirty_counts: dict[str, int] = defaultdict(int)
    for path in dirty_under_recon:
        parts = path.split("/")
        if len(parts) > 4:
            dirty_counts[parts[3]] += 1

    drivers: list[dict[str, Any]] = []
    for driver_dir in sorted((p for p in recon_root.iterdir() if p.is_dir()), key=lambda p: p.name):
        driver = driver_dir.name
        map_relative = (RECON_REL / driver / "reconstruction_map.json")
        map_path = legacy / map_relative
        if not map_path.is_file():
            continue
        reconstruction_map = load_json(map_path)
        tree = tree_inventory(driver_dir)
        mappings = reconstruction_map.get("mappings", [])
        function_count = reconstruction_map.get("function_count")
        if not isinstance(function_count, int):
            function_count = len(mappings) if isinstance(mappings, list) else 0

        candidate_sha = str(reconstruction_map.get("candidate_sha256", "")).lower() or None
        stock_sha = str(reconstruction_map.get("stock_sha256", "")).lower() or None
        matching_candidate_modules = sorted(
            path for path, digest in tree["file_hashes"].items()
            if path.lower().endswith(".ko") and candidate_sha and digest == candidate_sha
        )

        stock_relative = f"reference_modules/stock/{driver}.ko"
        stock_path = legacy / stock_relative
        stock_actual = sha256_file(stock_path) if stock_path.is_file() else None
        stock_size = stock_path.stat().st_size if stock_path.is_file() else None
        stock_sum = checksums.get(stock_relative)
        full_matches = full_by_sha.get(stock_actual or stock_sha or "", [])
        full_match = full_matches[0] if len(full_matches) == 1 else None
        stock_identity = bool(
            stock_actual
            and stock_sha == stock_actual
            and stock_sum == stock_actual
            and full_match
            and int(full_match.get("size", -1)) == stock_size
        )

        head_map_blob = git_blob(legacy, "HEAD", map_relative)
        upstream_map_blob = git_blob(legacy, "@{upstream}", map_relative) if upstream else None
        worktree_map_blob = git_worktree_blob(legacy, map_relative)
        file_record = status_drivers.get(driver, {})
        full_matches = full_by_sha.get(stock_sha or "", [])
        full_match = full_matches[0] if len(full_matches) == 1 else None
        full_relative = str(full_match.get("path", "")).replace("\\", "/") if full_match else None
        full_path = legacy / Path(full_relative) if full_relative else None
        full_actual = sha256_file(full_path) if full_path and full_path.is_file() else None
        full_size = full_path.stat().st_size if full_path and full_path.is_file() else None
        checksum_relative = next(
            (candidate for candidate in (stock_relative, full_relative) if candidate and candidate in checksums),
            None,
        )
        checksum_expected = checksums.get(checksum_relative) if checksum_relative else None
        full_size_matches = bool(
            full_match and full_size is not None and int(full_match.get("size", -1)) == full_size
        )
        stock_mirror_matches = bool(
            not stock_path.is_file()
            or (stock_actual == stock_sha and stock_path.stat().st_size == full_size)
        )
        stock_identity = bool(
            stock_sha
            and full_match
            and len(full_matches) == 1
            and full_actual == stock_sha
            and full_size_matches
            and stock_mirror_matches
        )
        drivers.append({
            "driver": driver,
            "status_manifest_entry_present": driver in status_drivers,
            "reconstruction_status": file_record.get("status", "UNRECORDED"),
            "reconstruction_map_status": reconstruction_map.get("status") or reconstruction_map.get("review_status"),
            "offline_gates_passed": file_record.get("offline_gates_passed"),
            "map_function_count": function_count,
            "reconstruction_map_sha256": sha256_file(map_path),
            "reconstruction_map_blob_head": head_map_blob,
            "reconstruction_map_blob_upstream": upstream_map_blob,
            "map_matches_head": bool(head_map_blob and worktree_map_blob == head_map_blob),
            "map_matches_upstream": bool(upstream_map_blob and worktree_map_blob == upstream_map_blob),
            "candidate_sha256": candidate_sha,
            "candidate_module_paths_matching_hash": matching_candidate_modules,
            "stock_sha256_from_map": stock_sha,
            "stock_module": {
                "stock_mirror_path": stock_relative,
                "stock_mirror_exists": stock_path.is_file(),
                "stock_mirror_size": stock_size,
                "stock_mirror_sha256": stock_actual,
                "full_vendor_manifest_path": full_relative,
                "full_vendor_artifact_exists": bool(full_path and full_path.is_file()),
                "full_vendor_artifact_size": full_size,
                "full_vendor_artifact_sha256": full_actual,
                "sha256sums_entry_path": checksum_relative,
                "sha256sums_entry_present": checksum_expected is not None,
                "sha256sums_entry_matches": (
                    checksum_expected == (stock_actual or full_actual)
                    if checksum_expected is not None else None
                ),
                "full_vendor_manifest_match_count": len(full_matches),
                "full_vendor_manifest_size_matches_artifact": full_size_matches,
                "stock_mirror_matches_identity": stock_mirror_matches,
                "identity_verified_by_sha256_and_size": stock_identity,
            },
            "working_tree_changes_under_driver": dirty_counts.get(driver, 0),
            "working_tree_inventory": {
                key: value for key, value in tree.items() if key != "file_hashes"
            },
            "official_destination": {
                "path_mapping": None,
                "file_presence": "NOT_ASSESSED",
                "migration_state": "HOLD_FOR_REVIEWED_DESTINATION_MAPPING",
            },
        })

    markers = [
        "kernel_platform/common/Makefile",
        "kernel/Makefile",
        "vendor/qcom/proprietary/zte-devicetree/qwjujube/zte-qwjujube-overlay.dtsi",
    ]
    official_markers = []
    for relative in markers:
        path = official / Path(relative)
        official_markers.append({
            "path": relative,
            "exists": path.is_file(),
            "size": path.stat().st_size if path.is_file() else None,
            "sha256": sha256_file(path) if path.is_file() else None,
        })

    all_stock_valid = all(driver["stock_module"]["identity_verified_by_sha256_and_size"] for driver in drivers)
    map_count_matches = len(drivers) == int(static_summary.get("curated_driver_count", -1))
    destination_has_git = (official / ".git").exists()
    migration_ready = bool(
        all_stock_valid
        and map_count_matches
        and not dirty_paths
        and ahead == 0
        and behind == 0
        and destination_has_git
        and all(driver["official_destination"]["path_mapping"] for driver in drivers)
    )

    return {
        "schema": "nx809j.legacy-to-official-migration-audit.v1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "policy": {
            "read_only": True,
            "source_writes": False,
            "official_tree_writes": False,
            "automatic_promotion": False,
        },
        "decision": "READY" if migration_ready else "HOLD",
        "hold_reasons": [
            reason for condition, reason in [
                (bool(dirty_paths), "Legacy checkout has uncommitted or untracked work; source snapshot is not clean."),
                (behind > 0, f"Legacy branch is {behind} commit(s) behind its upstream."),
                (not destination_has_git, "Official tree has no Git metadata; destination commit identity is unknown."),
                (not all(driver["official_destination"]["path_mapping"] for driver in drivers), "No per-driver official destination path has been reviewed."),
                (not all_stock_valid, "At least one stock module fails the map/SHA256SUMS/full-vendor hash-and-size identity check."),
                (not map_count_matches, "The number of reconstruction maps differs from the recorded curated-driver count."),
            ] if condition
        ],
        "source": {
            "repository": origin,
            "branch": branch,
            "head": head,
            "upstream": upstream,
            "upstream_commit": upstream_commit,
            "ahead_of_upstream": ahead,
            "behind_upstream": behind,
            "working_tree_dirty": bool(dirty_paths),
            "working_tree_change_count": len(dirty_paths),
            "reconstructed_tree_change_count": len(dirty_under_recon),
            "reconstructed_root": RECON_REL.as_posix(),
            "manifest_inputs": provenance_inputs,
        },
        "destination": {
            "tree_name": official.name,
            "git_metadata_present": destination_has_git,
            "candidate_identity_markers": official_markers,
            "target_path_mapping_count": sum(
                1 for driver in drivers if driver["official_destination"]["path_mapping"]
            ),
        },
        "legacy_static_status": {
            "status_manifest_driver_count": len(status_drivers),
            "reconstruction_map_count": len(drivers),
            "reconstruction_status_counts": dict(sorted(status_counts.items())),
            "static_build_audit": static_summary,
            "static_aligned_candidates": status_manifest.get("summary", {}).get("static_aligned_candidates", []),
            "hardware_validation": status_manifest.get("summary", {}).get("hardware_validation", "UNKNOWN"),
            "scope_warning": "The recorded 24/24 offline builds are build/ELF/KMI/traceability evidence only; they are not full-driver equivalence or hardware validation.",
        },
        "drivers": drivers,
        "required_before_any_source_promotion": [
            "Reconcile the dirty local checkout with its upstream and pin an exact source commit.",
            "Resolve all reconstruction maps missing from STATUS_MANIFEST; UNKNOWN/UNRECORDED is not a pass.",
            "Review a per-driver source-file and official destination-path mapping, including Kconfig/Makefile integration.",
            "Validate stock identity by SHA-256 and size, then function identity by section/address/extent and reject duplicate matches.",
            "Import and validate the decomposition/offline attestation without changing PASS, FAIL, or UNKNOWN.",
            "Reconcile G0-G5 with O0-O10; a build or Joern result alone cannot promote a driver.",
            "Start with the legal fixture, then zte_ir, zlog_common, and zte_tpd; do not automatically replay prior zte_tpd microtasks.",
            "Keep hardware and candidate-module evaluation disabled until its separate approval and protocol gates pass.",
        ],
    }


def main() -> int:
    workspace = Path(__file__).resolve().parents[2]
    shared_root = workspace.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--legacy-root",
        type=Path,
        default=shared_root / "drivers" / "zte-kernel-nx809j-drivers",
    )
    parser.add_argument(
        "--official-root",
        type=Path,
        default=shared_root / "NX809J_Android16_kernel(6.12.23)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=workspace / "docs" / "migration" / "legacy-to-official-audit-2026-11-28.json",
    )
    args = parser.parse_args()
    legacy = args.legacy_root.resolve()
    official = args.official_root.resolve()
    output = args.output.resolve()
    if not legacy.is_dir() or not official.is_dir():
        parser.error("Both source roots must exist.")
    if not output_is_outside_inputs(output, [legacy, official]):
        parser.error("The report output must be outside both input trees.")
    if output.exists():
        parser.error(f"Refusing to overwrite an existing report: {output.name}")

    report = build_report(legacy, official)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": output.relative_to(workspace).as_posix() if output.is_relative_to(workspace) else output.name,
        "decision": report["decision"],
        "drivers": len(report["drivers"]),
        "legacy_head": report["source"]["head"],
        "upstream_behind": report["source"]["behind_upstream"],
        "working_tree_changes": report["source"]["working_tree_change_count"],
        "reconstructed_tree_changes": report["source"]["reconstructed_tree_change_count"],
        "stock_identity_checks_passed": sum(
            1 for driver in report["drivers"]
            if driver["stock_module"]["identity_verified_by_sha256_and_size"]
        ),
        "destination_mappings": report["destination"]["target_path_mapping_count"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"migration audit failed: {error}", file=sys.stderr)
        raise SystemExit(2)
