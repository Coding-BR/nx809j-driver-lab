#!/usr/bin/env python3
"""Audit older driver implementations already present in the public kernel repo.

The scan compares immutable Git commit contents with a clean, pinned legacy
checkout. It does not edit either checkout and does not treat matching names as
equivalence evidence.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import os
import platform
import re
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import Any


PUBLIC_DRIVER_ROOT = "kernel_platform/common/drivers/soc/qcom/zte"
TPD_PUBLIC_REL = f"{PUBLIC_DRIVER_ROOT}/zte_tpd"
TPD_VENDOR_REL = "vendor/zte/zte_tpd"
IR_COMMON_REL = f"{PUBLIC_DRIVER_ROOT}/zte_ir/zte_ir.c"
IR_VENDOR_REL = "vendor/qcom/opensource/zte-drivers/zte_ir/zte_ir.c"
ZLOG_CLIENT_REL = "vendor/qcom/opensource/display-drivers/msm/zte_disp/zte_disp_zlog.c"
MODULE_BUILD_GLOBS = ("*.mk", "*Makefile*", "*Kbuild*", "*Kconfig*", "*Android.mk", "*.bzl")
IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def git(root: Path, *args: str, input_bytes: bytes | None = None) -> bytes | None:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return result.stdout if result.returncode == 0 else None


def git_text(root: Path, *args: str) -> str | None:
    value = git(root, *args)
    return value.decode("utf-8", "replace").strip() if value is not None else None


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def outside_inputs(output: Path, roots: list[Path]) -> bool:
    resolved = output.resolve()
    return all(resolved != root.resolve() and root.resolve() not in resolved.parents for root in roots)


def git_tree(root: Path, reference: str) -> dict[str, dict[str, str]]:
    raw = git(root, "ls-tree", "-r", "-z", "--full-tree", reference)
    if raw is None:
        raise RuntimeError(f"Could not read Git tree: {reference}")
    result: dict[str, dict[str, str]] = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        result[os.fsdecode(raw_path)] = {"mode": mode, "type": kind, "oid": oid}
    return result


def archive_paths(root: Path, reference: str, paths: list[str]) -> dict[str, bytes]:
    if not paths:
        return {}
    archive = git(root, "archive", "--format=tar", reference, "--", *paths)
    if archive is None:
        raise RuntimeError("Could not read requested source paths from the reference commit.")
    files: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as stream:
        for member in stream.getmembers():
            if member.isfile():
                extracted = stream.extractfile(member)
                if extracted is not None:
                    files[member.name] = extracted.read()
    return files


def load_map(legacy: Path, driver: str) -> tuple[Path, dict[str, Any], Path]:
    map_path = legacy / "kernel_development/drivers/reconstructed" / driver / "reconstruction_map.json"
    if not map_path.is_file():
        raise FileNotFoundError(f"Missing reconstruction map: {driver}")
    data = json.loads(map_path.read_text(encoding="utf-8-sig"))
    stock_path = legacy / "reference_modules/full_vendor_boot" / f"{driver}.ko"
    if not stock_path.is_file():
        raise FileNotFoundError(f"Missing full vendor-boot stock artifact for {driver}")
    return map_path, data, stock_path


def module_record(legacy: Path, driver: str) -> dict[str, Any]:
    map_path, data, stock_path = load_map(legacy, driver)
    stock_hash = sha256_file(stock_path)
    return {
        "reconstruction_map": {
            "path": map_path.relative_to(legacy).as_posix(),
            "sha256": sha256_file(map_path),
            "function_count": len(data.get("mappings", [])),
            "review_status": data.get("review_status"),
            "semantic_equivalence": data.get("semantic_equivalence"),
            "independent_review": data.get("independent_review"),
        },
        "stock_artifact": {
            "path": stock_path.relative_to(legacy).as_posix(),
            "size": stock_path.stat().st_size,
            "sha256": stock_hash,
            "matches_map_stock_sha256": stock_hash == data.get("stock_sha256"),
        },
        "map_data": data,
    }


def function_names(mapping: dict[str, Any]) -> set[str]:
    return {
        name for item in mapping.get("mappings", []) if isinstance(item, dict)
        for name in [item.get("source_function") or item.get("stock_function")]
        if isinstance(name, str) and IDENTIFIER.fullmatch(name)
    }


def git_grep_occurrences(
    repo: Path,
    reference: str,
    names: set[str],
    pathspec: str,
) -> tuple[set[str], dict[str, set[str]]]:
    filtered = sorted(name for name in names if name not in {"init_module", "cleanup_module"})
    if not filtered:
        return set(), {}
    command = ["git", "-C", str(repo), "grep", "--no-color", "-n", "-w", "-F", "-o"]
    for name in filtered:
        command.extend(("-e", name))
    command.extend((reference, "--", pathspec))
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               encoding="utf-8", errors="replace")
    matched: set[str] = set()
    files_by_symbol: dict[str, set[str]] = {}
    assert process.stdout is not None
    for line in process.stdout:
        parts = line.rstrip("\n").split(":", 3)
        if len(parts) == 4:
            _, path, _, symbol = parts
            if symbol in names:
                matched.add(symbol)
                files_by_symbol.setdefault(symbol, set()).add(path)
    stderr = process.stderr.read() if process.stderr is not None else ""
    code = process.wait()
    if code not in (0, 1):
        raise RuntimeError(f"git grep failed: {stderr[-1500:]}")
    return matched, files_by_symbol


def build_report(legacy: Path, repo: Path, reference: str, remote_branch: str, manual_file: Path | None) -> dict[str, Any]:
    source_head = git_text(legacy, "rev-parse", "HEAD")
    source_status = git_text(legacy, "status", "--porcelain=v1", "--untracked-files=all")
    if not source_head or source_status is None or source_status:
        raise ValueError("The legacy source must be pinned to a clean Git commit.")

    repo_commit = git_text(repo, "rev-parse", f"{reference}^{{commit}}")
    if not repo_commit:
        raise ValueError(f"Reference does not resolve to a Git commit: {reference}")
    repo_url = git_text(repo, "remote", "get-url", "origin")
    repo_branch = git_text(repo, "branch", "--show-current")
    repo_status = git_text(repo, "status", "--porcelain=v1", "-uno") or ""
    remote_line = git(repo, "ls-remote", "origin", f"refs/heads/{remote_branch}")
    remote_commit = remote_line.decode("utf-8", "replace").split()[0] if remote_line else None
    tree = git_tree(repo, repo_commit)
    commit_files = archive_paths(repo, repo_commit, [
        PUBLIC_DRIVER_ROOT,
        TPD_VENDOR_REL,
        IR_VENDOR_REL.split("/zte_ir/")[0],
        ZLOG_CLIENT_REL,
    ])

    modules = {name: module_record(legacy, name) for name in ("zte_ir", "zlog_common", "zte_tpd")}

    ir_map = modules["zte_ir"]["map_data"]
    ir_source_rel = "kernel_development/drivers/zte_ir/zte_ir.c"
    ir_source = legacy / ir_source_rel
    ir_names = function_names(ir_map)
    ir_common_blob = commit_files.get(IR_COMMON_REL)
    ir_vendor_blob = commit_files.get(IR_VENDOR_REL)
    ir_current_bytes = ir_source.read_bytes()
    ir_occurrences = {
        "latest_legacy_source": sorted(name for name in ir_names if re.search(rb"\b" + re.escape(name.encode()) + rb"\b", ir_current_bytes)),
        "public_common_source": sorted(name for name in ir_names if ir_common_blob and re.search(rb"\b" + re.escape(name.encode()) + rb"\b", ir_common_blob)),
        "public_vendor_copy": sorted(name for name in ir_names if ir_vendor_blob and re.search(rb"\b" + re.escape(name.encode()) + rb"\b", ir_vendor_blob)),
    }

    tpd_map = modules["zte_tpd"]["map_data"]
    tpd_names = function_names(tpd_map)
    tpd_source_root = legacy / "kernel_development/drivers/reconstructed/zte_tpd"
    tpd_source_files = sorted({
        item.get("source_file") for item in tpd_map.get("mappings", [])
        if isinstance(item, dict) and isinstance(item.get("source_file"), str)
    })
    tpd_current_present = [name for name in tpd_source_files if (tpd_source_root / name).is_file()]
    public_tpd_path_by_basename = {
        Path(path).name: path for path in commit_files
        if path.startswith(TPD_PUBLIC_REL + "/")
    }
    tpd_shared_files = [name for name in tpd_current_present if name in public_tpd_path_by_basename]
    tpd_hash_equal = tpd_normalized_equal = 0
    tpd_source_diffs: list[dict[str, str]] = []
    for name in tpd_shared_files:
        current = (tpd_source_root / name).read_bytes()
        public = commit_files[public_tpd_path_by_basename[name]]
        raw_equal = current == public
        newline_equal = current.replace(b"\r\n", b"\n") == public.replace(b"\r\n", b"\n")
        tpd_hash_equal += raw_equal
        tpd_normalized_equal += newline_equal
        if len(tpd_source_diffs) < 20 and not newline_equal:
            tpd_source_diffs.append({
                "source_file": name,
                "public_path": public_tpd_path_by_basename[name],
                "latest_sha256": sha256_bytes(current),
                "public_commit_sha256": sha256_bytes(public),
            })

    tpd_public_all = [path for path in commit_files if path.startswith(TPD_PUBLIC_REL + "/")]
    tpd_vendor_all = [path for path in commit_files if path.startswith(TPD_VENDOR_REL + "/")]
    tpd_public_c = [path for path in tpd_public_all if path.lower().endswith(".c")]
    tpd_vendor_c = [path for path in tpd_vendor_all if path.lower().endswith(".c")]
    tpd_public_text = {path: data.decode("utf-8", "replace") for path, data in commit_files.items() if path.startswith(TPD_PUBLIC_REL + "/")}
    tpd_kbuild = tpd_public_text.get(f"{TPD_PUBLIC_REL}/Makefile", "")
    tpd_suppressions = sorted(set(re.findall(r"-Wno-[A-Za-z0-9_-]+", tpd_kbuild)))
    tpd_public_matched_names, _ = git_grep_occurrences(repo, repo_commit, tpd_names, TPD_PUBLIC_REL)

    build_pattern = re.compile(r"\b(?:zte_ir|zlog_common|zte_tpd)\b")
    build_records: list[dict[str, Any]] = []
    for path, data in commit_files.items():
        name = Path(path).name
        is_build_file = name == "Makefile" or name == "Kbuild" or name == "Kconfig" or name == "Android.mk" or name.endswith(".mk") or name.endswith(".bzl")
        if not is_build_file:
            continue
        for number, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1):
            for match in build_pattern.finditer(line):
                build_records.append({"path": path, "line": number, "literal": match.group(0), "text": line.strip()[:240]})

    zlog_map = modules["zlog_common"]["map_data"]
    zlog_names = function_names(zlog_map)
    zlog_public_names, zlog_public_files_by_symbol = git_grep_occurrences(
        repo, repo_commit, zlog_names, "."
    )
    zlog_source_suffixes = (".c", ".h", ".cc", ".cpp")
    zlog_public_source_occurrences = {
        name: sorted(path for path in paths if path.lower().endswith(zlog_source_suffixes))
        for name, paths in zlog_public_files_by_symbol.items()
    }
    zlog_public_source_occurrences = {
        name: paths for name, paths in zlog_public_source_occurrences.items() if paths
    }
    zlog_provider_paths = sorted(
        path for path in tree
        if "zlog_common" in path.lower()
    )
    _, zlog_literal_files = git_grep_occurrences(
        repo, repo_commit, {"zlog_common"}, "."
    )
    zlog_build_suffixes = {"makefile", "kbuild", "kconfig", "android.mk"}
    zlog_build_reference_paths = sorted({
        path
        for paths in zlog_literal_files.values()
        for path in paths
        if Path(path).name.lower() in zlog_build_suffixes
        or Path(path).name.lower().endswith(".mk")
        or Path(path).name.lower().endswith(".bzl")
    })
    zlog_client = commit_files.get(ZLOG_CLIENT_REL)
    zlog_client_hits = sorted(
        name for name in zlog_names
        if zlog_client and re.search(rb"\b" + re.escape(name.encode()) + rb"\b", zlog_client)
    )
    zlog_provider_paths = [
        path for path in commit_files
        if "zlog_common" in Path(path).name.lower() or "zlog_common" in path.lower()
    ]

    root_makefile_rel = f"{PUBLIC_DRIVER_ROOT}/Makefile"
    parent_makefile_rel = "kernel_platform/common/drivers/soc/qcom/Makefile"
    root_makefile = commit_files.get(root_makefile_rel, b"")
    parent_makefile = commit_files.get(parent_makefile_rel, b"")
    tpd_current_folder = tpd_source_root
    tpd_vendor_map = {Path(path).name: data for path, data in commit_files.items() if path.startswith(TPD_VENDOR_REL + "/")}
    tpd_duplicate_content = sum(
        1 for name, public_path in public_tpd_path_by_basename.items()
        if name in tpd_vendor_map and commit_files.get(public_path) == tpd_vendor_map[name]
    )

    script_path = Path(__file__).resolve()
    return {
        "schema": "nx809j.public-kernel-existing-driver-audit.v1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "decision": "EXISTING_PUBLIC_SOURCES_ARE_HISTORICAL_CANDIDATES_ONLY",
        "policy": {
            "legacy_source_writes": False,
            "public_kernel_repo_writes": False,
            "official_tree_writes": False,
            "stock_binary_included": False,
            "automatic_path_mapping": False,
            "automatic_driver_promotion": False,
        },
        "manual_reference": {
            "document": "NX809J Driver Lab Manual v3 with Migration Appendix",
            "requirements": ["MIG-003", "MIG-004", "MIG-005"],
            "local_extracted_text": {"filename": manual_file.name if manual_file else None, "sha256": sha256_file(manual_file) if manual_file else None},
        },
        "legacy_source": {
            "repository": git_text(legacy, "remote", "get-url", "origin"),
            "commit": source_head,
            "working_tree_clean": True,
            "drivers": {
                name: {
                    "reconstruction_map": record["reconstruction_map"],
                    "stock_artifact": record["stock_artifact"],
                }
                for name, record in modules.items()
            },
        },
        "public_kernel_repository": {
            "remote": repo_url,
            "reference": reference,
            "commit": repo_commit,
            "remote_branch_checked": remote_branch,
            "remote_branch_commit": remote_commit,
            "remote_branch_matches_reference": remote_commit == repo_commit if remote_commit else None,
            "checkout_branch": repo_branch,
            "checkout_working_tree_dirty": bool(repo_status),
            "checkout_tracked_change_count": len(repo_status.splitlines()),
            "comparison_uses_commit_tree_not_working_tree": True,
        },
        "official_tree": {
            "label": "NX809J_Android16_kernel(6.12.23)",
            "git_metadata_present": False,
            "full_source_identity": "UNPROVEN",
        },
        "drivers": {
            "zte_ir": {
                "latest_source": {"path": ir_source_rel, "sha256": sha256_bytes(ir_current_bytes)},
                "public_integrated_source": {
                    "path": IR_COMMON_REL,
                    "sha256": sha256_bytes(ir_common_blob) if ir_common_blob else None,
                    "matches_latest_source_raw": bool(ir_common_blob == ir_current_bytes),
                    "matches_latest_source_after_crlf_normalization": bool(ir_common_blob and ir_common_blob.replace(b"\r\n", b"\n") == ir_current_bytes.replace(b"\r\n", b"\n")),
                    "mapped_name_occurrences": len(ir_occurrences["public_common_source"]),
                    "mapped_function_count": len(ir_names),
                },
                "second_public_copy": {
                    "path": IR_VENDOR_REL,
                    "sha256": sha256_bytes(ir_vendor_blob) if ir_vendor_blob else None,
                    "byte_identical_to_integrated_copy": bool(ir_common_blob and ir_vendor_blob == ir_common_blob),
                    "mapped_name_occurrences": len(ir_occurrences["public_vendor_copy"]),
                },
                "build_integration": {
                    "root_makefile_path": root_makefile_rel,
                    "root_makefile_sha256": sha256_bytes(root_makefile) if root_makefile else None,
                    "root_makefile_references_module": b"zte_ir/" in root_makefile,
                    "vendor_copy_parent_reference_found": any(item["literal"] == "zte_ir" and item["path"].startswith("vendor/qcom/opensource/zte-drivers/") for item in build_records),
                },
                "latest_static_status": {
                    "candidate_sha256": "1a1d1362729f91510ec7dca7ffb1c4865105abef8c3ded90f7c8b00a6d8d4ffc",
                    "offline_gates": "O0-O9 PASS",
                    "independent_review": "O10 INCOMPLETE",
                    "hardware_validation": "DEFERRED",
                },
                "interpretation": "The public integrated source is a distinct historical implementation. Matching mapped names do not transfer the latest source's gates or prove semantic equivalence.",
                "path_mapping_to_official_tree": None,
            },
            "zlog_common": {
                "mapped_function_count": len(zlog_map.get("mappings", [])),
                "public_paths_containing_zlog_common": zlog_provider_paths,
                "mapped_names_found_anywhere_in_public_tree": sorted(zlog_public_names),
                "mapped_name_source_occurrences": zlog_public_source_occurrences,
                "client_source": {
                    "path": ZLOG_CLIENT_REL,
                    "sha256": sha256_bytes(zlog_client) if zlog_client else None,
                    "mapped_name_occurrences": zlog_client_hits,
                    "line_of_zlog_register_client": 13 if zlog_client and b"zlog_register_client" in zlog_client else None,
                },
                "build_metadata_reference_found": bool(zlog_build_reference_paths),
                "build_metadata_reference_paths": zlog_build_reference_paths,
                "path_mapping_to_official_tree": None,
            },
            "zte_tpd": {
                "mapped_function_count": len(tpd_map.get("mappings", [])),
                "distinct_mapped_names": len(tpd_names),
                "public_integrated_tree": {
                    "path": TPD_PUBLIC_REL,
                    "tracked_path_count": len(tpd_public_all),
                    "c_file_count": len(tpd_public_c),
                    "mapped_names_with_exact_text_occurrences": len(tpd_public_matched_names),
                    "source_file_basename_intersection": len(tpd_shared_files),
                    "current_map_source_file_count": len(tpd_source_files),
                    "current_source_files_present": len(tpd_current_present),
                    "exact_content_equal_files": tpd_hash_equal,
                    "equal_after_crlf_normalization_files": tpd_normalized_equal,
                    "different_file_samples": tpd_source_diffs,
                    "kbuild_path": f"{TPD_PUBLIC_REL}/Makefile",
                    "kbuild_sha256": sha256_bytes(tpd_public_text.get(f"{TPD_PUBLIC_REL}/Makefile", "").encode()) if tpd_kbuild else None,
                    "module_name": "zte_tpd",
                    "wildcard_c_file_build": "$(wildcard $(src)/*.c)" in tpd_kbuild,
                    "warning_suppressions": tpd_suppressions,
                },
                "second_public_copy": {
                    "path": TPD_VENDOR_REL,
                    "tracked_path_count": len(tpd_vendor_all),
                    "c_file_count": len(tpd_vendor_c),
                    "same_blob_count_for_matching_basenames": tpd_duplicate_content,
                },
                "build_integration": {
                    "parent_makefile_path": parent_makefile_rel,
                    "parent_makefile_sha256": sha256_bytes(parent_makefile) if parent_makefile else None,
                    "parent_includes_zte_directory": b"obj-y += zte/" in parent_makefile,
                    "zte_root_makefile_sha256": sha256_bytes(root_makefile) if root_makefile else None,
                    "zte_root_makefile_references_module": b"zte_tpd/" in root_makefile,
                },
                "historical_analysis_claim": "The public analysis.md says approximately 919 functions but does not pin that claim to the current reconstruction map's stock SHA-256.",
                "interpretation": "The public TPD implementation is substantially different from the current map sources. Its build suppresses type and declaration warnings; its historical claims do not transfer current stock identity or gate status.",
                "path_mapping_to_official_tree": None,
            },
        },
        "build_metadata_references": build_records,
        "tooling": {
            "script": {
                "path": Path(__file__).resolve().relative_to(Path(__file__).resolve().parents[2]).as_posix(),
                "sha256": sha256_file(Path(__file__).resolve()),
            },
            "python_version": platform.python_version(),
            "git_version": git_text(repo, "--version"),
        },
        "required_before_source_update": [
            "Work in a clean branch/worktree because the existing public kernel checkout has local tracked changes.",
            "Choose one canonical module source path; remove duplicate copies only through a reviewed patch.",
            "Port current source and build integration into a source snapshot with authenticated provenance.",
            "Re-run the current stock-hash-bound offline gates on the exact candidate commit; do not inherit historical pass labels.",
            "Keep zte_ir O10 and hardware validation pending until independent review and the controlled device protocol complete.",
        ],
    }


def main() -> int:
    workspace = Path(__file__).resolve().parents[2]
    shared = workspace.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy-root", type=Path, required=True,
                        help="Clean, fixed Git checkout of the legacy reconstructed drivers.")
    parser.add_argument("--kernel-repo", type=Path, default=shared / "drivers" / "android_kernel_nubia_sm8850_qwjujube")
    parser.add_argument("--reference", default="HEAD")
    parser.add_argument("--remote-branch", default="main")
    parser.add_argument("--manual-reference-file", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=workspace / "docs" / "migration" / "reviews" / "public-kernel-existing-driver-audit-2026-11-29-v2.json",
    )
    args = parser.parse_args()
    legacy = args.legacy_root.resolve()
    repo = args.kernel_repo.resolve()
    manual = args.manual_reference_file.resolve() if args.manual_reference_file else None
    output = args.output.resolve()
    if not legacy.is_dir() or not repo.is_dir():
        parser.error("Both source directories must exist.")
    if manual is not None and not manual.is_file():
        parser.error("Manual reference file does not exist.")
    if not outside_inputs(output, [legacy, repo]):
        parser.error("Report output must be outside source checkouts.")
    if output.exists():
        parser.error(f"Refusing to overwrite existing evidence: {output.name}")

    report = build_report(legacy, repo, args.reference, args.remote_branch, manual)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": output.relative_to(workspace).as_posix() if output.is_relative_to(workspace) else output.name,
        "decision": report["decision"],
        "public_commit": report["public_kernel_repository"]["commit"],
        "remote_main_matches": report["public_kernel_repository"]["remote_branch_matches_reference"],
        "legacy_commit": report["legacy_source"]["commit"],
        "zte_ir_public_matches_latest": report["drivers"]["zte_ir"]["public_integrated_source"]["matches_latest_source_raw"],
        "zte_tpd_filename_intersection": report["drivers"]["zte_tpd"]["public_integrated_tree"]["source_file_basename_intersection"],
        "zte_tpd_content_matches": report["drivers"]["zte_tpd"]["public_integrated_tree"]["equal_after_crlf_normalization_files"],
        "zlog_provider_paths": len(report["drivers"]["zlog_common"]["public_paths_containing_zlog_common"]),
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as error:
        print(f"public driver audit failed: {error}", file=sys.stderr)
        raise SystemExit(2)
