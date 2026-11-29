#!/usr/bin/env python3
"""Compare an extracted kernel root's paths and sizes with a Git commit.

This read-only check can disprove an exact tree match from missing paths or
size differences. Matching paths and sizes do not prove matching contents; a
full blob-hash comparison is deliberately reported as not performed here.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any


IDENTITY_MARKERS = (
    "kernel_platform/common/Makefile",
    "kernel/Makefile",
    "vendor/qcom/proprietary/zte-devicetree/qwjujube/zte-qwjujube-overlay.dtsi",
)


def git(root: Path, *args: str, input_bytes: bytes | None = None) -> bytes | None:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        return None
    return result.stdout


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    if path.is_symlink():
        return hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
    return sha256_file(path)


def is_outside_inputs(output: Path, inputs: list[Path]) -> bool:
    resolved = output.resolve()
    return all(resolved != root.resolve() and root.resolve() not in resolved.parents for root in inputs)


def checked_git(root: Path, *args: str) -> str:
    result = git(root, *args)
    if result is None:
        raise RuntimeError(f"Git command failed: {' '.join(args)}")
    return result.decode("utf-8", "replace").strip()


def tree_entries(reference_root: Path, reference: str) -> list[tuple[str, str, str, str]]:
    raw = git(reference_root, "ls-tree", "-r", "-z", "--full-tree", reference)
    if raw is None:
        raise RuntimeError(f"Cannot read Git tree for reference: {reference}")
    entries = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        entries.append((mode, kind, oid, os.fsdecode(raw_path)))
    return entries


def batch_blob_sizes(reference_root: Path, entries: list[tuple[str, str, str, str]]) -> dict[str, int]:
    oids = [oid for _, kind, oid, _ in entries if kind == "blob"]
    if not oids:
        return {}
    output = git(
        reference_root,
        "cat-file",
        "--batch-check=%(objectname) %(objecttype) %(objectsize)",
        input_bytes=("\n".join(oids) + "\n").encode("ascii"),
    )
    if output is None:
        raise RuntimeError("Could not read reference blob sizes from Git.")
    sizes: dict[str, int] = {}
    for line in output.decode("ascii", "replace").splitlines():
        fields = line.split()
        if len(fields) == 3 and fields[1] == "blob":
            sizes[fields[0]] = int(fields[2])
    return sizes


def build_report(
    reference_root: Path,
    official_root: Path,
    reference: str,
    remote_branch: str,
    manual_file: Path | None,
) -> dict[str, Any]:
    resolved_commit = checked_git(reference_root, "rev-parse", f"{reference}^{{commit}}")
    if not re.fullmatch(r"[0-9a-fA-F]{40,64}", resolved_commit):
        raise ValueError("The reference must resolve to a full Git commit ID.")
    remote_url = checked_git(reference_root, "remote", "get-url", "origin")
    local_status = checked_git(reference_root, "status", "--porcelain=v1", "-uno")
    branch = checked_git(reference_root, "branch", "--show-current")
    remote_line = git(reference_root, "ls-remote", "origin", f"refs/heads/{remote_branch}")
    remote_commit = None
    if remote_line:
        fields = remote_line.decode("utf-8", "replace").split()
        if fields:
            remote_commit = fields[0]

    entries = tree_entries(reference_root, resolved_commit)
    blob_sizes = batch_blob_sizes(reference_root, entries)
    missing_top: Counter[str] = Counter()
    missing_subtree: Counter[str] = Counter()
    size_top: Counter[str] = Counter()
    size_subtree: Counter[str] = Counter()
    missing_samples: list[str] = []
    size_samples: list[dict[str, Any]] = []
    missing_count = size_difference_count = symlink_size_difference_count = 0
    checked_blobs = missing_git_blobs = 0
    submodules: list[str] = []

    for mode, kind, oid, relative in entries:
        if kind == "commit":
            submodules.append(relative)
            continue
        if kind != "blob":
            continue
        checked_blobs += 1
        target = official_root / Path(relative)
        parts = relative.split("/")
        top = parts[0] if len(parts) > 1 else "root-level"
        subtree = "/".join(parts[:2]) if len(parts) > 1 else f"root-level/{top}"
        if not target.exists():
            missing_count += 1
            missing_top[top] += 1
            missing_subtree[subtree] += 1
            if len(missing_samples) < 24:
                missing_samples.append(relative)
            continue

        expected_size = blob_sizes.get(oid)
        if expected_size is None:
            missing_git_blobs += 1
            continue
        if target.is_symlink():
            actual_size = len(os.fsencode(os.readlink(target)))
        elif target.is_file():
            actual_size = target.stat().st_size
        else:
            missing_count += 1
            missing_top[top] += 1
            missing_subtree[subtree] += 1
            if len(missing_samples) < 24:
                missing_samples.append(relative)
            continue

        if actual_size != expected_size:
            size_difference_count += 1
            size_top[top] += 1
            size_subtree[subtree] += 1
            if mode == "120000":
                symlink_size_difference_count += 1
            if len(size_samples) < 24:
                size_samples.append({
                    "path": relative,
                    "git_mode": mode,
                    "reference_blob_oid": oid,
                    "expected_blob_size": expected_size,
                    "official_path_size": actual_size,
                    "official_path_sha256": sha256_path(target),
                })

    worktree_dirty_paths = len(local_status.splitlines())
    markers = []
    for relative in IDENTITY_MARKERS:
        target = official_root / Path(relative)
        markers.append({
            "path": relative,
            "exists": target.is_file(),
            "sha256": sha256_file(target) if target.is_file() else None,
        })

    source_commit_matches_remote = remote_commit == resolved_commit if remote_commit else None
    same_paths_and_sizes = bool(
        checked_blobs == len([entry for entry in entries if entry[1] == "blob"])
        and missing_count == 0
        and size_difference_count == 0
        and missing_git_blobs == 0
        and not submodules
    )
    if not same_paths_and_sizes:
        decision = "PATH_OR_SIZE_MISMATCH"
        conclusion = (
            "This reference commit cannot identify the official tree as an exact repository snapshot. "
            "Missing paths and size differences disprove byte-for-byte full-tree equality; paths with "
            "matching sizes were not content-hashed, and the official tree still has no Git metadata."
        )
    elif source_commit_matches_remote is False:
        decision = "REMOTE_REFERENCE_DIFFERS"
        conclusion = "The selected reference commit is not the requested remote branch tip."
    elif source_commit_matches_remote is None:
        decision = "REMOTE_REFERENCE_UNVERIFIED"
        conclusion = "Path and size checks matched, but the selected commit could not be tied to the remote branch."
    else:
        decision = "CONTENT_IDENTITY_UNPROVEN"
        conclusion = (
            "Paths and sizes match the remote commit, but file contents were not all hashed and the official "
            "tree has no Git metadata; full source identity remains unproven."
        )
    return {
        "schema": "nx809j.official-root-reference-commit-comparison.v1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "decision": decision,
        "manual_reference": {
            "document": "NX809J Driver Lab Manual v3 with Migration Appendix",
            "requirements": ["MIG-001", "MIG-006"],
            "local_extracted_text": {
                "filename": manual_file.name if manual_file else None,
                "sha256": sha256_file(manual_file) if manual_file else None,
            },
        },
        "policy": {
            "reference_checkout_writes": False,
            "official_tree_writes": False,
            "full_content_hash_comparison": False,
            "automatic_source_identity_assignment": False,
        },
        "reference_repository": {
            "remote": remote_url,
            "local_branch": branch,
            "reference_commit": resolved_commit,
            "remote_branch_checked": remote_branch,
            "remote_branch_commit": remote_commit,
            "remote_branch_matches_reference": source_commit_matches_remote,
            "checkout_working_tree_dirty": bool(local_status),
            "checkout_tracked_change_count": worktree_dirty_paths,
            "comparison_uses_commit_tree_not_working_tree": True,
        },
        "official_tree": {
            "label": official_root.name,
            "git_metadata_present": (official_root / ".git").exists(),
            "identity_markers": markers,
        },
        "comparison": {
            "reference_tree_entry_count": len(entries),
            "reference_blob_count": sum(1 for entry in entries if entry[1] == "blob"),
            "reference_submodule_count": len(submodules),
            "reference_submodule_paths": submodules[:24],
            "blob_paths_checked_for_presence_and_size": checked_blobs,
            "git_blob_sizes_unavailable": missing_git_blobs,
            "missing_paths": missing_count,
            "missing_paths_by_top_level": dict(sorted(missing_top.items())),
            "missing_paths_by_subtree_top_2": dict(missing_subtree.most_common(30)),
            "size_differences": size_difference_count,
            "size_differences_by_top_level": dict(sorted(size_top.items())),
            "size_differences_by_subtree_top_2": dict(size_subtree.most_common(30)),
            "symlink_representation_size_differences": symlink_size_difference_count,
            "missing_path_samples": missing_samples,
            "size_difference_samples": size_samples,
            "full_content_hash_comparison_completed": False,
            "same_path_and_size_gate_passed": same_paths_and_sizes,
        },
        "tooling": {
            "script": {
                "path": Path(__file__).resolve().relative_to(Path(__file__).resolve().parents[2]).as_posix(),
                "sha256": sha256_file(Path(__file__).resolve()),
            },
            "python_version": platform.python_version(),
            "git_version": checked_git(reference_root, "--version"),
        },
        "conclusion": conclusion,
    }


def main() -> int:
    workspace = Path(__file__).resolve().parents[2]
    shared_root = workspace.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reference-root",
        type=Path,
        default=shared_root / "drivers" / "android_kernel_nubia_sm8850_qwjujube",
    )
    parser.add_argument(
        "--official-root",
        type=Path,
        default=shared_root / "NX809J_Android16_kernel(6.12.23)",
    )
    parser.add_argument("--reference", default="HEAD")
    parser.add_argument("--remote-branch", default="main")
    parser.add_argument("--manual-reference-file", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=workspace / "docs" / "migration" / "official-root-reference-comparison-2026-11-29.json",
    )
    args = parser.parse_args()

    reference_root = args.reference_root.resolve()
    official_root = args.official_root.resolve()
    output = args.output.resolve()
    manual_file = args.manual_reference_file.resolve() if args.manual_reference_file else None
    if not reference_root.is_dir() or not official_root.is_dir():
        parser.error("Both reference and official roots must exist.")
    if manual_file is not None and not manual_file.is_file():
        parser.error("The manual reference file must exist.")
    if not is_outside_inputs(output, [reference_root, official_root]):
        parser.error("The report output must be outside both input trees.")
    if output.exists():
        parser.error(f"Refusing to overwrite an existing report: {output.name}")

    report = build_report(
        reference_root,
        official_root,
        args.reference,
        args.remote_branch,
        manual_file,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": output.relative_to(workspace).as_posix() if output.is_relative_to(workspace) else output.name,
        "decision": report["decision"],
        "reference_commit": report["reference_repository"]["reference_commit"],
        "remote_branch_matches_reference": report["reference_repository"]["remote_branch_matches_reference"],
        "reference_blobs": report["comparison"]["reference_blob_count"],
        "missing_paths": report["comparison"]["missing_paths"],
        "size_differences": report["comparison"]["size_differences"],
        "symlink_size_differences": report["comparison"]["symlink_representation_size_differences"],
        "content_hash_comparison": report["comparison"]["full_content_hash_comparison_completed"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as error:
        print(f"official-root comparison failed: {error}", file=sys.stderr)
        raise SystemExit(2)
