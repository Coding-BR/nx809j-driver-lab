#!/usr/bin/env python3
"""Hash an extracted source tree and compare every path with one immutable Git tree.

The official tree is read-only input. Git blobs are read from the selected
commit, not from the reference checkout's working tree. The report is written
outside both inputs and never contains source contents.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any


def git(root: Path, *args: str) -> bytes | None:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return result.stdout if result.returncode == 0 else None


def git_text(root: Path, *args: str) -> str | None:
    raw = git(root, *args)
    return raw.decode("utf-8", "replace").strip() if raw is not None else None


def outside_inputs(output: Path, inputs: list[Path]) -> bool:
    resolved = output.resolve()
    return all(resolved != root.resolve() and root.resolve() not in resolved.parents for root in inputs)


def reference_blobs(root: Path, commit: str) -> dict[str, dict[str, Any]]:
    raw = git(root, "ls-tree", "-r", "-l", "-z", "--full-tree", commit)
    if raw is None:
        raise RuntimeError(f"Cannot read commit tree {commit}.")

    blobs: dict[str, dict[str, Any]] = {}
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        fields = metadata.split()
        if len(fields) != 4:
            raise RuntimeError("Unexpected `git ls-tree -l` record format.")
        mode, kind, oid, raw_size = fields
        if kind != b"blob":
            continue
        path = raw_path.decode("utf-8", "surrogateescape").replace("\\", "/")
        if raw_size == b"-":
            raise RuntimeError(f"Git did not report blob size for {path}.")
        blobs[path] = {
            "mode": mode.decode("ascii"),
            "oid": oid.decode("ascii"),
            "size": int(raw_size),
        }
    return blobs


def is_link(path: Path) -> bool:
    junction_check = getattr(path, "is_junction", None)
    return path.is_symlink() or bool(junction_check and junction_check())


def hash_bytes(raw: bytes) -> tuple[str, str]:
    sha256 = hashlib.sha256(raw).hexdigest()
    git_sha1 = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    return sha256, git_sha1


def hash_file(path: Path) -> tuple[int, str, str, bool]:
    before = path.stat()
    sha256 = hashlib.sha256()
    git_sha1 = hashlib.sha1(b"blob " + str(before.st_size).encode("ascii") + b"\0")
    total = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            total += len(block)
            sha256.update(block)
            git_sha1.update(block)
    after = path.stat()
    stable = (
        total == before.st_size == after.st_size
        and before.st_mtime_ns == after.st_mtime_ns
    )
    return total, sha256.hexdigest(), git_sha1.hexdigest(), stable


def inventory_paths(root: Path):
    for directory, subdirs, filenames in os.walk(root, topdown=True, followlinks=False):
        base = Path(directory)
        real_subdirs = []
        for name in sorted(subdirs):
            child = base / name
            if is_link(child):
                yield child, "symlink"
            else:
                real_subdirs.append(name)
        subdirs[:] = real_subdirs
        for name in sorted(filenames):
            child = base / name
            yield child, "symlink" if is_link(child) else "file"


def build_report(reference_root: Path, official_root: Path, reference: str, remote_branch: str) -> dict[str, Any]:
    resolved_commit = git_text(reference_root, "rev-parse", "--verify", f"{reference}^{{commit}}")
    if not resolved_commit:
        raise RuntimeError(f"Reference is not a commit: {reference}")
    blobs = reference_blobs(reference_root, resolved_commit)
    local_status = git_text(reference_root, "status", "--porcelain=v1", "--untracked-files=normal") or ""
    remote_url = git_text(reference_root, "remote", "get-url", "origin")
    remote_raw = git(reference_root, "ls-remote", "--heads", "origin", f"refs/heads/{remote_branch}")
    remote_tip = None
    if remote_raw:
        first = remote_raw.decode("utf-8", "replace").splitlines()[0].split()
        if len(first) == 2:
            remote_tip = first[0]

    counts: Counter[str] = Counter()
    by_top: dict[str, Counter[str]] = {}
    samples: dict[str, list[dict[str, Any]]] = {
        key: [] for key in ("not_in_reference", "size_difference", "content_difference", "read_error")
    }
    records: list[tuple[bytes, bytes, bytes, bytes]] = []
    total_bytes = 0
    start = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)

    for number, (path, kind) in enumerate(inventory_paths(official_root), 1):
        relative = path.relative_to(official_root).as_posix()
        path_bytes = relative.encode("utf-8", "surrogateescape")
        top_level = relative.split("/", 1)[0]
        bucket = by_top.setdefault(top_level, Counter())
        counts["official_path_count"] += 1
        bucket["official_path_count"] += 1
        link_mode_mismatch = False
        try:
            if kind == "symlink":
                raw_link = os.fsencode(os.readlink(path))
                size = len(raw_link)
                file_sha256, file_git_oid = hash_bytes(raw_link)
                current_mode = "symlink"
            else:
                size, file_sha256, file_git_oid, stable = hash_file(path)
                current_mode = "file"
                if not stable:
                    counts["changed_during_scan"] += 1
                    bucket["changed_during_scan"] += 1
        except OSError as error:
            counts["read_error_count"] += 1
            bucket["read_error_count"] += 1
            if len(samples["read_error"]) < 50:
                samples["read_error"].append({"path": relative, "error": type(error).__name__})
            continue

        total_bytes += size
        kind_bytes = kind.encode("ascii")
        size_bytes = str(size).encode("ascii")
        sha_bytes = file_sha256.encode("ascii")
        records.append((path_bytes, kind_bytes, size_bytes, sha_bytes))

        reference_entry = blobs.get(relative)
        if reference_entry is None:
            counts["not_in_reference_count"] += 1
            bucket["not_in_reference_count"] += 1
            classification = "not_in_reference"
            link_mode_mismatch = False
        else:
            expected_mode = "symlink" if reference_entry["mode"] == "120000" else "file"
            link_mode_mismatch = current_mode != expected_mode
            if size != reference_entry["size"]:
                counts["size_difference_count"] += 1
                bucket["size_difference_count"] += 1
                classification = "size_difference"
            elif file_git_oid != reference_entry["oid"]:
                counts["content_difference_count"] += 1
                bucket["content_difference_count"] += 1
                classification = "content_difference"
            else:
                counts["exact_git_blob_match_count"] += 1
                bucket["exact_git_blob_match_count"] += 1
                classification = "exact_git_blob_match"
            if link_mode_mismatch:
                counts["file_type_difference_count"] += 1
                bucket["file_type_difference_count"] += 1
            if classification != "exact_git_blob_match" and len(samples[classification]) < 50:
                samples[classification].append({
                    "path": relative,
                    "official_type": current_mode,
                    "official_size": size,
                    "official_sha256": file_sha256,
                    "reference_mode": reference_entry["mode"],
                    "reference_size": reference_entry["size"],
                    "reference_blob_oid": reference_entry["oid"],
                })

        if number % 10_000 == 0:
            print(
                f"hashed={number} bytes={total_bytes} exact={counts['exact_git_blob_match_count']} "
                f"different={counts['content_difference_count'] + counts['size_difference_count']} "
                f"extra={counts['not_in_reference_count']}",
                flush=True,
            )

    tree_hash = hashlib.sha256()
    for path_bytes, kind_bytes, size_bytes, sha_bytes in sorted(records):
        tree_hash.update(path_bytes)
        tree_hash.update(b"\0")
        tree_hash.update(kind_bytes)
        tree_hash.update(b"\0")
        tree_hash.update(size_bytes)
        tree_hash.update(b"\0")
        tree_hash.update(sha_bytes)
        tree_hash.update(b"\n")

    official_paths = counts["official_path_count"]
    exact = counts["exact_git_blob_match_count"]
    unmatched = official_paths - exact
    remote_matches = remote_tip == resolved_commit if remote_tip else None
    if counts["read_error_count"] or counts["changed_during_scan"]:
        decision = "INCOMPLETE_HASH_COVERAGE"
    elif remote_matches is None:
        decision = "REFERENCE_REMOTE_UNVERIFIED"
    elif remote_matches is False:
        decision = "REFERENCE_NOT_REMOTE_TIP"
    elif unmatched == 0:
        decision = "ALL_OFFICIAL_PATHS_MATCH_COMMIT_BLOBS"
    elif exact == 0:
        decision = "NO_EXACT_CONTENT_MATCHES"
    else:
        decision = "PARTIAL_CONTENT_MATCH"

    return {
        "schema": "nx809j.official-tree-content-provenance.v1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "decision": decision,
        "scope": {
            "official_root_label": official_root.name,
            "official_root_git_metadata_present": (official_root / ".git").exists(),
            "reference_commit": resolved_commit,
            "reference_remote": remote_url,
            "remote_branch": remote_branch,
            "remote_branch_tip": remote_tip,
            "remote_branch_matches_commit": remote_matches,
            "reference_checkout_dirty": bool(local_status),
            "reference_checkout_dirty_entry_count": len(local_status.splitlines()),
            "hashes_commit_blobs_not_worktree": True,
            "official_tree_writes": False,
            "reference_checkout_writes": False,
        },
        "official_tree_manifest": {
            "path_count": official_paths,
            "regular_file_and_symlink_bytes": total_bytes,
            "content_tree_sha256": tree_hash.hexdigest(),
            "tree_hash_definition": "SHA256 over sorted UTF-8 relative path, entry type, size, and content SHA-256 records; excludes permissions and directory timestamps.",
            "hash_coverage_complete": counts["read_error_count"] == 0 and counts["changed_during_scan"] == 0,
            "read_error_count": counts["read_error_count"],
            "changed_during_scan_count": counts["changed_during_scan"],
        },
        "comparison": {
            "official_paths_exactly_matching_commit_blob": exact,
            "official_paths_with_size_difference": counts["size_difference_count"],
            "official_paths_with_same_size_but_different_content": counts["content_difference_count"],
            "official_paths_absent_from_reference_commit": counts["not_in_reference_count"],
            "official_paths_with_file_type_difference": counts["file_type_difference_count"],
            "reference_blob_path_count": len(blobs),
            "per_top_level": {
                key: dict(sorted(value.items())) for key, value in sorted(by_top.items())
            },
            "samples": samples,
        },
        "interpretation": (
            "An exact blob match proves byte identity for that path at the selected commit. "
            "It does not prove the extracted tree is complete, legally redistributable, or originated from that commit. "
            "Any path not matched remains outside the provenance claim."
        ),
        "tooling": {
            "script_path": Path(__file__).resolve().relative_to(Path(__file__).resolve().parents[2]).as_posix(),
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "python_version": platform.python_version(),
            "git_version": git_text(reference_root, "--version"),
            "started_utc": start.isoformat(),
        },
    }


def main() -> int:
    workspace = Path(__file__).resolve().parents[2]
    shared_root = workspace.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reference-root", type=Path,
        default=shared_root / "drivers" / "android_kernel_nubia_sm8850_qwjujube",
    )
    parser.add_argument(
        "--official-root", type=Path,
        default=shared_root / "NX809J_Android16_kernel(6.12.23)",
    )
    parser.add_argument("--reference", default="HEAD")
    parser.add_argument("--remote-branch", default="main")
    parser.add_argument(
        "--output", type=Path,
        default=workspace / "docs" / "migration" / "official-tree-content-provenance-2026-11-29.json",
    )
    args = parser.parse_args()
    reference_root = args.reference_root.resolve(strict=True)
    official_root = args.official_root.resolve(strict=True)
    output = args.output.resolve()
    if not reference_root.is_dir() or not official_root.is_dir():
        parser.error("Both reference and official roots must be directories.")
    if not outside_inputs(output, [reference_root, official_root]):
        parser.error("Report output must be outside both source trees.")
    if output.exists():
        parser.error(f"Refusing to overwrite existing report: {output.name}")

    report = build_report(reference_root, official_root, args.reference, args.remote_branch)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": output.relative_to(workspace).as_posix() if output.is_relative_to(workspace) else output.name,
        "decision": report["decision"],
        "official_paths": report["official_tree_manifest"]["path_count"],
        "exact_commit_blobs": report["comparison"]["official_paths_exactly_matching_commit_blob"],
        "size_differences": report["comparison"]["official_paths_with_size_difference"],
        "same_size_content_differences": report["comparison"]["official_paths_with_same_size_but_different_content"],
        "paths_absent_from_reference": report["comparison"]["official_paths_absent_from_reference_commit"],
        "official_tree_sha256": report["official_tree_manifest"]["content_tree_sha256"],
        "hash_coverage_complete": report["official_tree_manifest"]["hash_coverage_complete"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as error:
        print(f"official-tree content verification failed: {error}", file=sys.stderr)
        raise SystemExit(2)
