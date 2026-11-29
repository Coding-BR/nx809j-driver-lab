#!/usr/bin/env python3
"""Create a metadata-only snapshot linking legacy driver states to the official NX809J kernel target."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import uuid
from datetime import datetime, timezone


NAMESPACE = uuid.UUID("5639a0fb-61bb-4f8e-a308-695b7f6a7044")
MAP_ROOT = pathlib.Path("kernel_development/drivers/reconstructed")
MANIFEST_PATH = pathlib.Path("reference_modules/FULL_VENDOR_BOOT_MANIFEST.json")

CATEGORIES = {
    "zte_tpd": "Touchscreen",
    "ftmmod": "Touchscreen",
    "haptic_86938": "Haptics",
    "aw86320": "Haptics",
    "aw9620x": "Proximity",
    "fp_goodix": "Fingerprint",
    "zte_fingerprint": "Fingerprint",
    "zte_ir": "Infrared",
    "zte_led": "Display",
    "gpio_keys_nubia": "Input",
    "soc_fan": "Cooling",
    "zte_power_supply": "Power",
    "zte_charger_policy": "Power",
    "zte_sensor_sensitivity": "Sensors",
    "zte_stats_info": "System",
    "zte_ramdisk_reboot": "System",
    "zte_reboot_ext": "System",
    "zte_misc": "System",
    "zte_imem_info": "System",
    "nubia_hw_version": "System",
    "rdbg": "Diagnostics",
    "zlog_common": "Logging",
    "zlog_exception": "Logging",
    "zlog_test": "Logging",
}

EXACT_STATES = {"promoted_offline_exact"}
DEVIATION_STATES = {"hardened_stock_deviation", "candidate_hardening_deviation"}
REVIEW_STATES = {"reviewed", "candidate_under_static_validation", "in_progress", "unknown"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_output(repo: pathlib.Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return result.stdout.strip()


def git_bytes(repo: pathlib.Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
    )
    return result.stdout


def modinfo_name(entry: dict, fallback: str) -> str:
    values = (entry.get("modinfo") or {}).get("name") or []
    if isinstance(values, str):
        return fallback if values == "%s" else values
    if not values:
        return fallback
    valid = [str(value) for value in values if value and value != "%s"]
    return fallback if not valid else valid[-1]


def status_from_map(mapping: dict, key: str) -> str:
    value = mapping.get(key)
    if value is None or value == "":
        return "NOT_RECORDED"
    return str(value)


def parse_mapping(driver_name: str, index: int, mapping: dict) -> dict:
    stock_function = mapping.get("stock_function")
    stock_entry = mapping.get("stock_entry") or mapping.get("entry") or mapping.get("address")
    source_function = mapping.get("source_function")
    identity = stock_function or source_function or f"function_{index:04d}"
    function_key = f"{identity}@{stock_entry}" if stock_entry else identity
    raw_status = str(mapping.get("status") or "UNSPECIFIED")
    normalized_status = raw_status.lower()
    evidence = mapping.get("evidence") or []
    if isinstance(evidence, dict):
        evidence = [str(value) for value in evidence.values() if isinstance(value, str)]
    if not isinstance(evidence, list):
        evidence = [str(evidence)]

    return {
        "function_key": str(function_key),
        "stock_function": str(stock_function) if stock_function is not None else None,
        "source_file": str(mapping["source_file"]) if mapping.get("source_file") else None,
        "source_function": str(source_function) if source_function is not None else None,
        "stock_entry": str(stock_entry) if stock_entry is not None else None,
        "status": raw_status,
        "semantic_equivalence": str(mapping.get("semantic_equivalence")) if mapping.get("semantic_equivalence") is not None else None,
        "independent_review": str(mapping.get("independent_review")) if mapping.get("independent_review") is not None else None,
        "attestation": str(mapping.get("attestation")) if mapping.get("attestation") else None,
        "evidence": [str(item) for item in evidence[:32]],
        "_normalized_status": normalized_status,
    }


def build_kernel_target(kernel_root: pathlib.Path) -> dict:
    kernel_root = kernel_root.resolve(strict=True)
    common_makefile = kernel_root / "kernel_platform/common/Makefile"
    board_root = kernel_root / "vendor/qcom/proprietary/zte-devicetree/qwjujube"
    touch_root = kernel_root / "vendor/qcom/opensource/touch-drivers"
    if not common_makefile.is_file():
        raise FileNotFoundError(f"Makefile do kernel comum ausente: {common_makefile}")
    if not board_root.is_dir() or not touch_root.is_dir():
        raise FileNotFoundError("A árvore oficial precisa conter o overlay qwjujube e os drivers de toque Qualcomm.")

    version_fields: dict[str, str] = {}
    for line in common_makefile.read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.match(r"^(VERSION|PATCHLEVEL|SUBLEVEL|EXTRAVERSION)\s*=\s*(.*?)\s*$", line)
        if match:
            version_fields[match.group(1)] = match.group(2)
    if not {"VERSION", "PATCHLEVEL", "SUBLEVEL"} <= version_fields.keys():
        raise ValueError(f"Não foi possível ler a versão Linux em {common_makefile}")
    version = ".".join(version_fields[name] for name in ("VERSION", "PATCHLEVEL", "SUBLEVEL"))
    version += version_fields.get("EXTRAVERSION", "")

    build_config = kernel_root / "kernel_platform/common/build.config.aarch64"
    if not build_config.is_file():
        raise FileNotFoundError("O build.config.aarch64 esperado não existe na árvore oficial.")
    manifest_paths = {common_makefile, build_config}

    board_paths = {
        path for path in board_root.rglob("*")
        if path.is_file() and path.suffix.lower() in {".dts", ".dtsi", ".c", ".h", ".k"}
    }
    touch_source_extensions = {".c", ".h", ".s", ".asm", ".bzl"}
    touch_build_files = {"makefile", "kbuild", "kconfig", "android.mk", "build.bazel"}
    touch_paths = {
        path for path in touch_root.rglob("*")
        if path.is_file() and (
            path.suffix.lower() in touch_source_extensions or path.name.lower() in touch_build_files
        )
    }
    manifest_paths.update(board_paths)
    manifest_paths.update(touch_paths)

    manifest_lines = []
    for path in sorted(manifest_paths, key=lambda item: item.relative_to(kernel_root).as_posix()):
        relative = path.relative_to(kernel_root).as_posix()
        manifest_lines.append(f"{relative}\0{sha256_file(path)}")
    manifest_hash = sha256_bytes("\n".join(manifest_lines).encode("utf-8"))

    git_root: pathlib.Path | None = None
    try:
        reported_root = pathlib.Path(git_output(kernel_root, "rev-parse", "--show-toplevel")).resolve()
        if reported_root == kernel_root:
            git_root = reported_root
    except (OSError, subprocess.CalledProcessError):
        pass

    return {
        "version": version,
        "source_root": kernel_root.name,
        "source_status": "GIT_VERSIONED_SOURCE" if git_root else "SOURCE_BUNDLE_NO_GIT_METADATA",
        "source_manifest_sha256": manifest_hash,
        "manifest_file_count": len(manifest_paths),
        "board_file_count": len(board_paths),
    }


def build_import(repo: pathlib.Path, kernel_root: pathlib.Path, source_ref: str | None = None) -> dict:
    repo = repo.resolve(strict=True)
    source_map_entries: list[tuple[str, bytes, datetime]] = []
    if source_ref:
        source_head = git_output(repo, "rev-parse", "--verify", f"{source_ref}^{{commit}}")
        source_clean = True
        dirty_count = 0
        manifest_bytes = git_bytes(repo, "show", f"{source_head}:{MANIFEST_PATH.as_posix()}")
        commit_time = datetime.fromisoformat(
            git_output(repo, "show", "-s", "--format=%cI", source_head)
        )
        map_listing = git_bytes(
            repo, "ls-tree", "-r", "-z", "--name-only", source_head, "--", MAP_ROOT.as_posix()
        )
        map_paths = sorted(
            path.decode("utf-8")
            for path in map_listing.split(b"\0")
            if path and path.endswith(b"/reconstruction_map.json")
        )
        source_map_entries = [
            (map_path, git_bytes(repo, "show", f"{source_head}:{map_path}"), commit_time)
            for map_path in map_paths
        ]
    else:
        manifest_file = repo / MANIFEST_PATH
        if not manifest_file.is_file():
            raise FileNotFoundError(f"Manifesto ausente: {manifest_file}")
        manifest_bytes = manifest_file.read_bytes()
        source_head = git_output(repo, "rev-parse", "HEAD")
        git_status = git_output(repo, "status", "--porcelain=v1", "--untracked-files=normal")
        dirty_count = len([line for line in git_status.splitlines() if line.strip()])
        source_clean = dirty_count == 0
        for map_file in sorted((repo / MAP_ROOT).glob("*/reconstruction_map.json")):
            source_map_entries.append((
                map_file.relative_to(repo).as_posix(),
                map_file.read_bytes(),
                datetime.fromtimestamp(map_file.stat().st_mtime, timezone.utc),
            ))
    manifest = json.loads(manifest_bytes)

    stock_entries = []
    for entry in manifest.get("entries", []):
        path = str(entry.get("path") or "")
        if path.lower().endswith(".ko"):
            module_name = modinfo_name(entry, pathlib.PurePosixPath(path).stem)
            stock_entries.append((module_name, entry))
    expected_count = int(manifest.get("module_count", len(stock_entries)))
    if len(stock_entries) != expected_count:
        raise ValueError(f"Manifesto declara {expected_count} módulos, mas contém {len(stock_entries)} entradas .ko.")

    stock_by_name: dict[str, dict] = {}
    for module_name, entry in stock_entries:
        if module_name in stock_by_name:
            raise ValueError(f"Nome de módulo duplicado no manifesto stock: {module_name}")
        stock_by_name[module_name] = entry

    mapped_by_name: dict[str, tuple[dict, str, datetime, list[dict]]] = {}
    map_hashes: list[str] = []
    for map_path, raw, fallback_updated_at in source_map_entries:
        map_document = json.loads(raw)
        module_name = str(map_document.get("driver") or pathlib.PurePosixPath(map_path).parent.name)
        mappings = map_document.get("mappings") or []
        if not isinstance(mappings, list):
            raise ValueError(f"Campo mappings não é lista em {map_path}")
        parsed = [parse_mapping(module_name, index, item) for index, item in enumerate(mappings)]
        map_hash = sha256_bytes(raw)
        map_hashes.append(f"{module_name}:{map_hash}")
        generated = map_document.get("generated_utc")
        if generated:
            try:
                updated_at = datetime.fromisoformat(str(generated).replace("Z", "+00:00"))
            except ValueError:
                updated_at = fallback_updated_at
        else:
            updated_at = fallback_updated_at
        mapped_by_name[module_name] = (map_document, map_hash, updated_at, parsed)

    all_names = sorted(set(stock_by_name) | set(mapped_by_name))
    drivers = []
    for module_name in all_names:
        stock_entry = stock_by_name.get(module_name)
        map_info = mapped_by_name.get(module_name)
        if map_info:
            map_document, map_hash, updated_at, mappings = map_info
        else:
            map_document, map_hash, updated_at, mappings = {}, None, None, []

        statuses = [str(item["_normalized_status"]) for item in mappings]
        exact_count = sum(status in EXACT_STATES for status in statuses)
        deviation_count = sum(status in DEVIATION_STATES for status in statuses)
        review_count = sum(status in REVIEW_STATES or status not in EXACT_STATES | DEVIATION_STATES for status in statuses)

        relative_path = str((stock_entry or {}).get("path") or f"kernel_development/drivers/reconstructed/{module_name}")
        map_candidate = map_document.get("candidate_sha256")
        map_stock = map_document.get("stock_sha256")
        if stock_entry:
            stock_hash = str(stock_entry.get("sha256") or "") or None
            size_bytes = int(stock_entry.get("size") or 0)
            display_name = modinfo_name(stock_entry, module_name)
        else:
            stock_hash = str(map_stock) if map_stock else None
            size_bytes = None
            display_name = module_name

        drivers.append({
            "module_name": module_name,
            "display_name": display_name.replace("_", " "),
            "category": CATEGORIES.get(module_name, "System"),
            "path": relative_path,
            "sha256": stock_hash,
            "size_bytes": size_bytes,
            "has_reconstruction_map": bool(map_info),
            "reconstruction_state": "INCOMPLETE" if map_info else "NOT_STARTED",
            "hardware_validation": status_from_map(map_document, "hardware_validation"),
            "independent_review": status_from_map(map_document, "independent_review"),
            "semantic_equivalence": status_from_map(map_document, "semantic_equivalence"),
            "function_count": len(mappings),
            "offline_exact_count": exact_count,
            "deviation_count": deviation_count,
            "review_count": review_count,
            "stock_sha256": str(map_stock) if map_stock else None,
            "candidate_sha256": str(map_candidate) if map_candidate else None,
            "map_sha256": map_hash,
            "source_updated_at": updated_at.isoformat() if updated_at else None,
            "needs_reconciliation": True,
            "mappings": [{key: value for key, value in item.items() if not key.startswith("_")} for item in mappings],
        })

    function_count = sum(driver["function_count"] for driver in drivers)
    manifest_hash = sha256_bytes(manifest_bytes)
    kernel_target = build_kernel_target(kernel_root)
    snapshot_material = "\n".join([
        source_head,
        str(source_clean),
        str(dirty_count),
        manifest_hash,
        *map_hashes,
        kernel_target["source_manifest_sha256"],
    ])
    snapshot_id = uuid.uuid5(NAMESPACE, sha256_bytes(snapshot_material.encode("utf-8")))

    return {
        "snapshot_id": str(snapshot_id),
        "source_repo": "Coding-BR/zte-kernel-nx809j-drivers",
        "source_head": source_head,
        "source_worktree_clean": source_clean,
        "dirty_item_count": dirty_count,
        "source_manifest_sha256": sha256_bytes(snapshot_material.encode("utf-8")),
        "imported_at": datetime.now(timezone.utc).isoformat(),
        "inventory_module_count": expected_count,
        "mapped_driver_count": len(mapped_by_name),
        "mapped_function_count": function_count,
        "kernel_target": kernel_target,
        "drivers": drivers,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", required=True, type=pathlib.Path)
    parser.add_argument("--kernel-root", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    parser.add_argument(
        "--source-ref",
        help="Read only the specified immutable Git commit instead of the checkout's working tree.",
    )
    args = parser.parse_args()
    try:
        document = build_import(args.repo_root, args.kernel_root, args.source_ref)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        temporary = args.output.with_suffix(args.output.suffix + ".tmp")
        temporary.write_text(json.dumps(document, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        temporary.replace(args.output)
        print(json.dumps({
            "snapshot_id": document["snapshot_id"],
            "source_head": document["source_head"],
            "source_worktree_clean": document["source_worktree_clean"],
            "dirty_item_count": document["dirty_item_count"],
            "inventory_module_count": document["inventory_module_count"],
            "mapped_driver_count": document["mapped_driver_count"],
            "mapped_function_count": document["mapped_function_count"],
            "kernel_target": document["kernel_target"],
            "output": str(args.output.resolve()),
        }, ensure_ascii=False))
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError, json.JSONDecodeError) as error:
        print(f"NX809J snapshot import failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
