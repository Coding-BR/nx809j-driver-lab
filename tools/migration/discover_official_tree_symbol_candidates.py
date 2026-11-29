#!/usr/bin/env python3
"""Find exploratory exact-name overlaps in an official kernel source tree.

This is a read-only discovery aid. Text matches are not reviewed path mappings,
source equivalence, or evidence about NX809J behavior. The report is written
outside both input trees and never promotes a driver.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any


SOURCE_GLOBS = ("*.c", "*.h", "*.s", "*.S")
EXCLUDED_GLOBS = (
    "!**/.git/**",
    "!**/.repo/**",
    "!**/out/**",
    "!**/build/**",
    "!**/prebuilts/**",
    "!**/bazel-*/**",
)
GENERIC_MODULE_SYMBOLS = {"init_module", "cleanup_module"}
IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
IDENTITY_MARKERS = (
    "kernel_platform/common/Makefile",
    "kernel/Makefile",
    "vendor/qcom/proprietary/zte-devicetree/qwjujube/zte-qwjujube-overlay.dtsi",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git(root: Path, *args: str) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        return None
    return result.stdout.decode("utf-8", "replace").strip()


def is_outside_inputs(output: Path, inputs: list[Path]) -> bool:
    resolved = output.resolve()
    return all(resolved != root.resolve() and root.resolve() not in resolved.parents for root in inputs)


def load_driver_maps(
    legacy: Path,
) -> tuple[dict[str, set[str]], dict[str, set[str]], dict[str, dict[str, str]]]:
    reconstructed = legacy / "kernel_development" / "drivers" / "reconstructed"
    if not reconstructed.is_dir():
        raise FileNotFoundError(f"Missing reconstructed driver tree: {reconstructed}")

    per_driver: dict[str, set[str]] = {}
    symbol_drivers: dict[str, set[str]] = defaultdict(set)
    map_records: dict[str, dict[str, str]] = {}
    for map_path in sorted(reconstructed.glob("*/reconstruction_map.json")):
        driver = map_path.parent.name
        data = json.loads(map_path.read_text(encoding="utf-8-sig"))
        mappings = data.get("mappings", [])
        if not isinstance(mappings, list):
            raise ValueError(f"Invalid mappings list: {map_path}")
        names = {
            mapping.get("source_function") or mapping.get("stock_function")
            for mapping in mappings
            if isinstance(mapping, dict)
        }
        names = {
            name for name in names
            if isinstance(name, str)
            and name not in GENERIC_MODULE_SYMBOLS
            and IDENTIFIER.fullmatch(name)
        }
        per_driver[driver] = names
        map_records[driver] = {
            "path": map_path.relative_to(legacy).as_posix(),
            "sha256": sha256_file(map_path),
        }
        for name in names:
            symbol_drivers[name].add(driver)

    if not per_driver:
        raise ValueError(f"No reconstruction maps found under {reconstructed}")
    return per_driver, symbol_drivers, map_records


def rg_details(executable: str) -> dict[str, str]:
    resolved = Path(executable).resolve()
    version = subprocess.run(
        [str(resolved), "--version"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    ).stdout.splitlines()[0]
    return {"version": version, "sha256": sha256_file(resolved)}


def scan(
    official: Path,
    rg_executable: str,
    symbol_drivers: dict[str, set[str]],
    max_lines_per_symbol: int,
) -> tuple[dict[str, dict[str, dict[str, list[int]]]], dict[str, int]]:
    hits: dict[str, dict[str, dict[str, set[int]]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(set))
    )
    symbols = sorted(symbol_drivers)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False, suffix=".txt") as stream:
        pattern_file = Path(stream.name)
        stream.write("\n".join(symbols) + "\n")

    command = [
        rg_executable,
        "--json",
        "--no-heading",
        "--no-ignore",
        "--hidden",
        "-w",
        "-F",
        "-f",
        str(pattern_file),
    ]
    for glob in SOURCE_GLOBS + EXCLUDED_GLOBS:
        command.extend(("--glob", glob))
    command.append(str(official))

    stats: dict[str, int] = {}
    process: subprocess.Popen[str] | None = None
    try:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert process.stdout is not None
        for line in process.stdout:
            event = json.loads(line)
            kind = event.get("type")
            data = event.get("data", {})
            if kind == "match":
                path = Path(data["path"]["text"]).resolve().relative_to(official).as_posix()
                line_number = int(data.get("line_number", 0))
                for submatch in data.get("submatches", []):
                    symbol = submatch.get("match", {}).get("text", "")
                    for driver in symbol_drivers.get(symbol, ()):
                        hits[driver][path][symbol].add(line_number)
            elif kind == "summary":
                raw_stats = data.get("stats", {})
                stats = {
                    key: int(raw_stats.get(key, 0))
                    for key in ("bytes_searched", "matches", "searches", "searches_with_match")
                }
        stderr = process.stderr.read() if process.stderr is not None else ""
        exit_code = process.wait()
        if exit_code not in (0, 1):
            raise RuntimeError(f"ripgrep failed with exit code {exit_code}: {stderr[-2000:]}")
        if stderr.strip():
            stats["stderr_bytes"] = len(stderr.encode("utf-8", "replace"))
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            process.wait()
        pattern_file.unlink(missing_ok=True)

    trimmed: dict[str, dict[str, dict[str, list[int]]]] = {}
    for driver, files in hits.items():
        trimmed[driver] = {}
        for path, names in files.items():
            trimmed[driver][path] = {
                name: sorted(lines)[:max_lines_per_symbol]
                for name, lines in names.items()
            }
    return trimmed, stats


def candidate_signal(
    symbol_count: int,
    mapped_count: int,
    rare_symbol_count: int,
) -> str:
    coverage = symbol_count / mapped_count if mapped_count else 0.0
    if symbol_count >= 3 and coverage >= 0.25 and rare_symbol_count >= 2:
        return "MULTI_SYMBOL_CLUSTER_REVIEW_FIRST"
    if symbol_count >= 2 or rare_symbol_count >= 1:
        return "SPARSE_OR_POSSIBLY_SHARED_NAMES_REVIEW_REQUIRED"
    return "LOW_SPECIFICITY_TEXT_OVERLAP"


def build_report(
    legacy: Path,
    official: Path,
    manual_file: Path | None,
    max_candidates: int,
    max_lines_per_symbol: int,
) -> dict[str, Any]:
    per_driver, symbol_drivers, map_records = load_driver_maps(legacy)
    source_head = git(legacy, "rev-parse", "HEAD")
    source_status = git(legacy, "status", "--porcelain=v1", "--untracked-files=all")
    if not source_head or not re.fullmatch(r"[0-9a-fA-F]{40,64}", source_head):
        raise ValueError("The legacy source must have a pinned Git commit before scanning.")
    if source_status is None:
        raise ValueError("Could not verify the legacy source working-tree status.")
    if source_status:
        raise ValueError("The legacy source checkout must be clean before scanning.")

    rg_executable = shutil.which("rg")
    if not rg_executable:
        raise FileNotFoundError("ripgrep (`rg`) is required for the bounded source scan.")
    hits, rg_stats = scan(official, rg_executable, symbol_drivers, max_lines_per_symbol)

    global_symbol_paths: dict[str, set[str]] = defaultdict(set)
    for files in hits.values():
        for path, symbols in files.items():
            for symbol in symbols:
                global_symbol_paths[symbol].add(path)
    global_file_counts = {symbol: len(paths) for symbol, paths in global_symbol_paths.items()}

    drivers: list[dict[str, Any]] = []
    for driver in sorted(per_driver):
        map_symbols = per_driver[driver]
        file_candidates: list[dict[str, Any]] = []
        for relative, matched in hits.get(driver, {}).items():
            rare = sorted(name for name in matched if global_file_counts[name] <= 5)
            weight = sum(1.0 / math.log2(2 + global_file_counts[name]) for name in matched)
            if not rare and len(matched) < 3:
                continue
            candidate_path = official / Path(relative)
            file_candidates.append({
                "path": relative,
                "file_sha256": sha256_file(candidate_path),
                "matched_symbol_count": len(matched),
                "mapped_symbol_coverage": round(len(matched) / len(map_symbols), 6) if map_symbols else 0.0,
                "rare_symbol_count": len(rare),
                "rank_score_inverse_log_file_frequency": round(weight, 6),
                "matched_symbols": {
                    name: {
                        "global_source_file_frequency": global_file_counts[name],
                        "line_numbers_capped": matched[name],
                    }
                    for name in sorted(matched)
                },
                "signal": candidate_signal(len(matched), len(map_symbols), len(rare)),
                "match_kind": "EXACT_IDENTIFIER_TEXT_OCCURRENCE_NOT_FUNCTION_DEFINITION",
                "reviewed_destination_mapping": False,
            })
        file_candidates.sort(key=lambda row: (
            -row["rare_symbol_count"],
            -row["rank_score_inverse_log_file_frequency"],
            -row["matched_symbol_count"],
            row["path"],
        ))
        selected = file_candidates[:max_candidates]
        drivers.append({
            "driver": driver,
            "map_function_count": sum(
                1 for _ in json.loads(
                    (legacy / "kernel_development" / "drivers" / "reconstructed" / driver / "reconstruction_map.json")
                    .read_text(encoding="utf-8-sig")
                ).get("mappings", [])
            ),
            "distinct_search_symbols": len(map_symbols),
            "matched_search_symbols": len({
                symbol for file_row in hits.get(driver, {}).values() for symbol in file_row
            }),
            "candidate_file_count_before_top_limit": len(file_candidates),
            "candidate_paths": selected,
            "path_mapping": None,
            "migration_state": "UNASSESSED_HOLD_FOR_MANUAL_REVIEW",
        })

    markers = []
    for relative in IDENTITY_MARKERS:
        path = official / Path(relative)
        markers.append({
            "path": relative,
            "exists": path.is_file(),
            "sha256": sha256_file(path) if path.is_file() else None,
        })

    combined_map_digest = hashlib.sha256(json.dumps(
        map_records, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")).hexdigest()
    script_path = Path(__file__).resolve()
    return {
        "schema": "nx809j.official-tree-symbol-candidate-discovery.v1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "decision": "EXPLORATORY_ONLY",
        "manual_reference": {
            "document": "NX809J Driver Lab Manual v3 with Migration Appendix",
            "requirements": ["MIG-001", "MIG-002", "MIG-006"],
            "rule": "No candidate is promoted by import, upstream similarity, or name overlap.",
            "local_extracted_text": {
                "filename": manual_file.name if manual_file else None,
                "sha256": sha256_file(manual_file) if manual_file else None,
            },
        },
        "policy": {
            "source_tree_writes": False,
            "official_tree_writes": False,
            "automatic_path_mapping": False,
            "automatic_driver_promotion": False,
            "text_match_proves_equivalence": False,
        },
        "source": {
            "repository": git(legacy, "remote", "get-url", "origin"),
            "commit": source_head,
            "working_tree_dirty": False,
            "snapshot_pinned_and_clean": True,
            "map_count": len(map_records),
            "combined_reconstruction_map_sha256": combined_map_digest,
            "reconstruction_maps": dict(sorted(map_records.items())),
        },
        "official_tree": {
            "label": official.name,
            "git_metadata_present": (official / ".git").exists(),
            "full_tree_identity": "UNPROVEN_NO_GIT_METADATA",
            "identity_markers": markers,
        },
        "search": {
            "script": {
                "path": script_path.relative_to(Path(__file__).resolve().parents[2]).as_posix(),
                "sha256": sha256_file(script_path),
            },
            "tool": "ripgrep",
            "tool_version": rg_details(rg_executable),
            "python_version": platform.python_version(),
            "symbol_count": len(symbol_drivers),
            "symbol_source": "source_function, falling back to stock_function in each reconstruction_map.json",
            "excluded_symbols": sorted(GENERIC_MODULE_SYMBOLS),
            "exact_match_only": True,
            "searched_source_globs": list(SOURCE_GLOBS),
            "excluded_globs": list(EXCLUDED_GLOBS),
            "rg_stats": rg_stats,
            "limitations": [
                "Matches may be calls, declarations, comments, or unrelated code; they are not parsed function definitions.",
                "Common symbol names can produce unrelated matches; file-frequency weighting only prioritizes review.",
                "A missing match is not proof that an implementation is absent or functionally different.",
                "The official tree has no Git commit identity; marker hashes and matched-file hashes do not identify the full tree.",
            ],
        },
        "summary": {
            "driver_count": len(drivers),
            "candidate_driver_count": sum(bool(driver["candidate_paths"]) for driver in drivers),
            "reviewed_path_mapping_count": 0,
            "decision": "HOLD",
        },
        "drivers": drivers,
        "required_before_migration": [
            "Pin and authenticate the complete official-tree source snapshot.",
            "Review each candidate source definition and the module Kconfig/Makefile/build integration.",
            "Map stock identity by SHA-256 plus function section/address/extent; reject name-only matches.",
            "Reproduce the local offline gates at the pinned source and toolchain revisions.",
            "Keep every driver INCOMPLETE/UNKNOWN until its required gates and independent review pass.",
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
        default=workspace / "docs" / "migration" / "official-tree-symbol-candidates-2026-11-29.json",
    )
    parser.add_argument("--manual-reference-file", type=Path)
    parser.add_argument("--max-candidates-per-driver", type=int, default=12)
    parser.add_argument("--max-lines-per-symbol", type=int, default=4)
    args = parser.parse_args()

    legacy = args.legacy_root.resolve()
    official = args.official_root.resolve()
    output = args.output.resolve()
    manual_file = args.manual_reference_file.resolve() if args.manual_reference_file else None
    if args.max_candidates_per_driver < 1 or args.max_lines_per_symbol < 1:
        parser.error("candidate and line limits must be positive")
    if not legacy.is_dir() or not official.is_dir():
        parser.error("Both source roots must exist.")
    if manual_file is not None and not manual_file.is_file():
        parser.error("The manual reference file must exist.")
    if not is_outside_inputs(output, [legacy, official]):
        parser.error("The report output must be outside both input trees.")
    if output.exists():
        parser.error(f"Refusing to overwrite an existing report: {output.name}")

    report = build_report(
        legacy,
        official,
        manual_file,
        args.max_candidates_per_driver,
        args.max_lines_per_symbol,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": output.relative_to(workspace).as_posix() if output.is_relative_to(workspace) else output.name,
        "decision": report["decision"],
        "drivers": report["summary"]["driver_count"],
        "drivers_with_candidates": report["summary"]["candidate_driver_count"],
        "reviewed_path_mappings": report["summary"]["reviewed_path_mapping_count"],
        "source_commit": report["source"]["commit"],
        "source_dirty": report["source"]["working_tree_dirty"],
        "official_tree_git_metadata": report["official_tree"]["git_metadata_present"],
        "rg_stats": report["search"]["rg_stats"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as error:
        print(f"official-tree symbol discovery failed: {error}", file=sys.stderr)
        raise SystemExit(2)
