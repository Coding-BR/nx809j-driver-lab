#!/usr/bin/env python3
"""Record exact Git-blob provenance for public and reconstructed zte_ir sources.

The audit reads immutable Git objects plus the selected legacy and official
trees. It writes one report outside all input roots and never changes a source.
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
import tarfile
from pathlib import Path
from typing import Any


PUBLIC_COMMON = "kernel_platform/common/drivers/soc/qcom/zte/zte_ir/zte_ir.c"
PUBLIC_VENDOR = "vendor/qcom/opensource/zte-drivers/zte_ir/zte_ir.c"
PUBLIC_ROOT_MAKEFILE = "kernel_platform/common/drivers/soc/qcom/zte/Makefile"
PUBLIC_MODULE_MAKEFILE = "kernel_platform/common/drivers/soc/qcom/zte/zte_ir/Makefile"
LEGACY_CANDIDATE = "kernel_development/drivers/reconstructed/zte_ir/zte_ir.c"
LEGACY_CURRENT = "kernel_development/drivers/zte_ir/zte_ir.c"
LEGACY_MAP = "kernel_development/drivers/reconstructed/zte_ir/reconstruction_map.json"
LEGACY_STOCK = "reference_modules/full_vendor_boot/zte_ir.ko"
IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def git(root: Path, *args: str, check: bool = True) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if check and result.returncode != 0:
        message = result.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {message}")
    return result.stdout


def git_text(root: Path, *args: str, check: bool = True) -> str:
    return git(root, *args, check=check).decode("utf-8", "replace").strip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def contained(output: Path, root: Path) -> bool:
    resolved_output = output.resolve()
    resolved_root = root.resolve()
    return resolved_output == resolved_root or resolved_root in resolved_output.parents


def commit_file(root: Path, commit: str, path: str) -> dict[str, Any] | None:
    blob_id = git_text(root, "rev-parse", f"{commit}:{path}", check=False)
    if not blob_id:
        return None
    data = git(root, "cat-file", "blob", blob_id)
    return {
        "path": path,
        "git_blob": blob_id,
        "sha256": sha256(data),
        "size_bytes": len(data),
        "line_count": len(data.splitlines()),
        "mapped_identifier_hits": None,
    }


def archive_file(root: Path, commit: str, path: str) -> bytes | None:
    archive = git(root, "archive", "--format=tar", commit, "--", path, check=False)
    if not archive:
        return None
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
        for member in tar.getmembers():
            if member.isfile() and member.name == path:
                stream = tar.extractfile(member)
                return stream.read() if stream else None
    return None


def symbol_names(mapping: dict[str, Any]) -> list[str]:
    names = {
        item.get("source_function") or item.get("stock_function")
        for item in mapping.get("mappings", [])
        if isinstance(item, dict)
    }
    return sorted(name for name in names if isinstance(name, str) and IDENTIFIER.fullmatch(name))


def symbol_hits(data: bytes, names: list[str]) -> list[str]:
    return [name for name in names if re.search(rb"\b" + re.escape(name.encode()) + rb"\b", data)]


def build_report(legacy: Path, kernel: Path, official: Path, reference: str, remote_branch: str) -> dict[str, Any]:
    legacy_commit = git_text(legacy, "rev-parse", "HEAD")
    legacy_status = git_text(legacy, "status", "--porcelain=v1", "--untracked-files=all")
    if legacy_status:
        raise ValueError("The legacy reconstruction checkout must be clean and pinned.")

    kernel_commit = git_text(kernel, "rev-parse", f"{reference}^{{commit}}")
    if not kernel_commit:
        raise ValueError(f"Reference does not resolve to a commit: {reference}")
    remote = git_text(kernel, "remote", "get-url", "origin", check=False)
    remote_line = git(kernel, "ls-remote", "origin", f"refs/heads/{remote_branch}", check=False)
    remote_commit = remote_line.decode("utf-8", "replace").split()[0] if remote_line else None

    map_path = legacy / LEGACY_MAP
    candidate_path = legacy / LEGACY_CANDIDATE
    current_path = legacy / LEGACY_CURRENT
    stock_path = legacy / LEGACY_STOCK
    for required in (map_path, candidate_path, current_path, stock_path):
        if not required.is_file():
            raise FileNotFoundError(f"Missing required legacy input: {required.relative_to(legacy)}")

    map_data = json.loads(map_path.read_text(encoding="utf-8-sig"))
    names = symbol_names(map_data)
    candidate = candidate_path.read_bytes()
    current_source = current_path.read_bytes()
    stock_hash = sha256_file(stock_path)

    public_common = commit_file(kernel, kernel_commit, PUBLIC_COMMON)
    public_vendor = commit_file(kernel, kernel_commit, PUBLIC_VENDOR)
    if public_common is None:
        raise FileNotFoundError(f"Public reference commit has no {PUBLIC_COMMON}")
    if public_vendor is None:
        raise FileNotFoundError(f"Public reference commit has no {PUBLIC_VENDOR}")
    common_blob = git(kernel, "cat-file", "blob", public_common["git_blob"])
    vendor_blob = git(kernel, "cat-file", "blob", public_vendor["git_blob"])
    public_common["mapped_identifier_hits"] = len(symbol_hits(common_blob, names))
    public_vendor["mapped_identifier_hits"] = len(symbol_hits(vendor_blob, names))

    archive_bytes = archive_file(kernel, kernel_commit, PUBLIC_COMMON)
    normalized_archive_matches_blob = bool(
        archive_bytes is not None
        and archive_bytes.replace(b"\r\n", b"\n") == common_blob.replace(b"\r\n", b"\n")
    )
    root_makefile = git(kernel, "show", f"{kernel_commit}:{PUBLIC_ROOT_MAKEFILE}", check=False).decode("utf-8", "replace")
    module_makefile = git(kernel, "show", f"{kernel_commit}:{PUBLIC_MODULE_MAKEFILE}", check=False).decode("utf-8", "replace")

    official_common = official / PUBLIC_COMMON
    official_vendor = official / PUBLIC_VENDOR
    official_parent_makefile = official / PUBLIC_ROOT_MAKEFILE

    return {
        "schema": "nx809j.zte-ir-exact-git-blob-audit.v1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "decision": "NO_DESTINATION_PATH_APPROVED",
        "policy": {
            "legacy_tree_writes": False,
            "official_tree_writes": False,
            "stock_binary_included": False,
            "automatic_path_mapping": False,
            "semantic_equivalence_claim": False,
        },
        "legacy_source": {
            "repository": "https://github.com/Coding-BR/zte-kernel-nx809j-drivers.git",
            "commit": legacy_commit,
            "working_tree_clean": True,
            "reconstruction_map": {
                "path": LEGACY_MAP,
                "sha256": sha256_file(map_path),
                "function_count": len(map_data.get("mappings", [])),
                "distinct_mapped_function_names": len(names),
                "candidate_module_sha256": map_data.get("candidate_sha256"),
                "stock_module_sha256": map_data.get("stock_sha256"),
                "stock_sha256_matches_map": stock_hash == map_data.get("stock_sha256"),
            },
            "reconstructed_source": {
                "path": LEGACY_CANDIDATE,
                "sha256": sha256(candidate),
                "size_bytes": len(candidate),
                "mapped_identifier_hits": len(symbol_hits(candidate, names)),
            },
            "separate_driver_source": {
                "path": LEGACY_CURRENT,
                "sha256": sha256(current_source),
                "size_bytes": len(current_source),
                "note": "This is a separate tracked source path; it is not the reconstructed candidate file.",
            },
        },
        "public_kernel_reference": {
            "repository": remote,
            "reference_commit": kernel_commit,
            "remote_branch": remote_branch,
            "remote_branch_commit": remote_commit,
            "remote_branch_matches_reference": remote_commit == kernel_commit,
            "checkout_working_tree_dirty": bool(git_text(kernel, "status", "--porcelain=v1", "-uno")),
            "comparison_reads_immutable_git_objects": True,
            "integrated_source": public_common,
            "second_vendor_copy": {
                **public_vendor,
                "byte_identical_to_integrated_source": public_vendor["git_blob"] == public_common["git_blob"],
            },
            "build_integration": {
                "parent_makefile_path": PUBLIC_ROOT_MAKEFILE,
                "parent_makefile_references_module": "obj-m += zte_ir/" in root_makefile,
                "module_makefile_path": PUBLIC_MODULE_MAKEFILE,
                "module_makefile_text": module_makefile.strip(),
            },
            "git_archive_materialization": {
                "sha256": sha256(archive_bytes) if archive_bytes is not None else None,
                "size_bytes": len(archive_bytes) if archive_bytes is not None else None,
                "crlf_count": archive_bytes.count(b"\r\n") if archive_bytes is not None else None,
                "normalized_bytes_match_git_blob": normalized_archive_matches_blob,
                "interpretation": "Archive materialization changes LF to CRLF on this Windows checkout; use git_blob and sha256 from cat-file for immutable source identity.",
            },
        },
        "official_tree": {
            "label": "NX809J_Android16_kernel(6.12.23)",
            "git_metadata_present": (official / ".git").exists(),
            "full_source_identity": "UNPROVEN",
            "public_common_source_exists": official_common.is_file(),
            "public_vendor_source_exists": official_vendor.is_file(),
            "public_parent_makefile_exists": official_parent_makefile.is_file(),
            "path_mapping": None,
        },
        "comparison": {
            "candidate_source_sha256": sha256(candidate),
            "public_git_blob_sha256": public_common["sha256"],
            "source_bytes_identical": candidate == common_blob,
            "mapped_function_names": len(names),
            "mapped_names_found_in_candidate": len(symbol_hits(candidate, names)),
            "mapped_names_found_in_public_source": len(symbol_hits(common_blob, names)),
            "interpretation": "Identifier presence and differing bytes do not establish function-body equivalence. The public build rule and duplicate copy are historical leads only.",
        },
        "required_before_migration": [
            "Authenticate a complete source snapshot for the official extracted tree.",
            "Review the current eight mapped function bodies against the exact stock module and the public Git-blob source.",
            "Review one canonical destination and its Kbuild/Kconfig integration without inheriting historical gate results.",
            "Keep the destination mapping null until independent source and build review is complete.",
        ],
        "tooling": {
            "script": "tools/migration/audit_exact_zte_ir_git_blob.py",
            "script_sha256": sha256_file(Path(__file__).resolve()),
            "python_version": platform.python_version(),
            "git_version": git_text(kernel, "--version"),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy-root", required=True, type=Path)
    parser.add_argument("--kernel-repo", required=True, type=Path)
    parser.add_argument("--official-root", required=True, type=Path)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--remote-branch", default="main")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    legacy = args.legacy_root.resolve(strict=True)
    kernel = args.kernel_repo.resolve(strict=True)
    official = args.official_root.resolve(strict=True)
    output = args.output.resolve()
    if any(contained(output, root) for root in (legacy, kernel, official)):
        raise ValueError("Report output must be outside all source roots.")
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite report: {output}")

    report = build_report(legacy, kernel, official, args.reference, args.remote_branch)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({
        "output": output.as_posix(),
        "sha256": sha256_file(output),
        "decision": report["decision"],
        "public_blob": report["public_kernel_reference"]["integrated_source"]["git_blob"],
        "official_mapping": report["official_tree"]["path_mapping"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
