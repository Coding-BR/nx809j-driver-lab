#!/usr/bin/env python3
"""Compare a supplied GKI Module.symvers with a hash bound stock module inventory."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from audit_module_kmi_compatibility import AuditError, parse_module


def read_symvers(data: bytes) -> dict[str, int]:
    versions: dict[str, int] = {}
    for number, line in enumerate(data.decode("utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        columns = line.split()
        if (
            len(columns) < 4
            or not re.fullmatch(r"0x[0-9a-fA-F]{8}", columns[0])
            or not columns[3].startswith("EXPORT_SYMBOL")
        ):
            raise ValueError(f"invalid Module.symvers row {number}")
        symbol, crc = columns[1], int(columns[0], 16)
        if symbol in versions and versions[symbol] != crc:
            raise ValueError(f"conflicting CRCs in Module.symvers for {symbol}")
        versions[symbol] = crc
    if "module_layout" not in versions:
        raise ValueError("Module.symvers does not contain module_layout")
    return versions


def compare_stock(root: Path, item: dict, versions: dict[str, int]) -> dict:
    name = item["module_name"]
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", name):
        raise ValueError(f"invalid module name in stock inventory: {name!r}")
    expected_hash = item["reference"]["sha256"]
    path = (root / f"{name}.ko").resolve()
    if path.parent != root:
        raise ValueError(f"{name}.ko resolves outside the stock root")
    module = parse_module(path, name)
    if module["sha256"] != expected_hash:
        raise ValueError(f"stock SHA-256 disagrees with the inventory for {name}")
    if module["machine_id"] != 183 or module["elf_type"] != "ET_REL":
        raise ValueError(f"{name} is not a relocatable AArch64 ELF")
    stock = {symbol: int(crc, 16) for symbol, crc in module["versions"].items()}
    if "module_layout" not in stock or any(crc > 0xFFFFFFFF for crc in stock.values()):
        raise ValueError(f"{name} has an incomplete or invalid modversion table")
    missing = sorted(stock.keys() - versions.keys())
    shared = stock.keys() & versions.keys()
    mismatches = [
        {"symbol": symbol, "stock_crc32": f"{stock[symbol]:08x}", "gki_crc32": f"{versions[symbol]:08x}"}
        for symbol in sorted(shared)
        if stock[symbol] != versions[symbol]
    ]
    if mismatches:
        decision = "CRC_MISMATCH"
    elif missing:
        decision = "GKI_TABLE_INCOMPLETE_FOR_STOCK_IMPORTS"
    else:
        decision = "ALL_STOCK_VERSIONED_IMPORTS_MATCH_GKI"
    return {
        "module": name,
        "stock_sha256": module["sha256"],
        "stock_module_layout_crc32": f"{stock['module_layout']:08x}",
        "stock_versioned_imports": len(stock),
        "matched": len(shared) - len(mismatches),
        "missing_symbols": missing,
        "mismatches": mismatches,
        "decision": decision,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symvers", type=Path, required=True)
    parser.add_argument("--expected-symvers-sha256", required=True)
    parser.add_argument("--stock-root", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, required=True,
                        help="Existing audit_curated_module_kmi_corpus.py JSON report")
    args = parser.parse_args()
    try:
        table = args.symvers.read_bytes()
        digest = hashlib.sha256(table).hexdigest()
        if digest != args.expected_symvers_sha256.lower():
            raise ValueError("Module.symvers SHA-256 disagrees with the expected artifact")
        versions = read_symvers(table)
        inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
        stock_root = args.stock_root.resolve()
        modules = [compare_stock(stock_root, item, versions) for item in inventory["modules"]]
        if not modules or len({row["module"] for row in modules}) != len(modules):
            raise ValueError("the stock inventory is empty or contains duplicate modules")
    except (AuditError, OSError, ValueError, KeyError, TypeError) as error:
        print(f"GKI comparison incomplete: {error}", file=sys.stderr)
        return 3

    summary = {
        "modules": len(modules),
        "all_imports_match": sum(row["decision"] == "ALL_STOCK_VERSIONED_IMPORTS_MATCH_GKI" for row in modules),
        "modules_with_missing_symbols": sum(bool(row["missing_symbols"]) for row in modules),
        "modules_with_crc_mismatch": sum(bool(row["mismatches"]) for row in modules),
        "matched_import_entries": sum(row["matched"] for row in modules),
        "missing_import_entries": sum(len(row["missing_symbols"]) for row in modules),
        "mismatched_import_entries": sum(len(row["mismatches"]) for row in modules),
    }
    print(json.dumps({
        "schema": "nx809j-gki-symvers-stock-comparison/v1",
        "scope": "Versioned imports in the identified stock files compared with the supplied table",
        "symvers_sha256": digest,
        "gki_export_count": len(versions),
        "gki_module_layout_crc32": f"{versions['module_layout']:08x}",
        "summary": summary,
        "modules": modules,
    }, indent=2))
    if summary["modules_with_crc_mismatch"]:
        return 2
    if summary["modules_with_missing_symbols"]:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
