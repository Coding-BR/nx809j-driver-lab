#!/usr/bin/env python3
"""Resolve GKI table gaps against CRCs exported by the declared stock dependencies."""

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

from audit_module_kmi_compatibility import AuditError, parse_module


def stock_path(root: Path, name: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", name):
        raise ValueError(f"invalid stock module name: {name!r}")
    path = (root / f"{name}.ko").resolve()
    if path.parent != root:
        raise ValueError(f"{name}.ko resolves outside the stock root")
    return path


@lru_cache(maxsize=None)
def read_dependencies_and_exports(path: Path) -> tuple[list[str], dict[str, tuple[str, str]]]:
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_type"] != "ET_REL" or elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError(f"{path.name}: expected a relocatable little endian AArch64 module")
        metadata = elf.get_section_by_name(".modinfo")
        symbols = elf.get_section_by_name(".symtab")
        if metadata is None or symbols is None:
            raise ValueError(f"{path.name}: missing modinfo or symbol table")
        depends = next(
            (item[8:].decode("ascii").split(",") for item in metadata.data().split(b"\0")
             if item.startswith(b"depends=") and len(item) > 8),
            [],
        )
        offsets: dict[int, list[int]] = defaultdict(list)
        for section in elf.iter_sections():
            if isinstance(section, RelocationSection):
                offsets[section["sh_info"]].extend(reloc["r_offset"] for reloc in section.iter_relocations())
        defined = {
            sym.name: sym for sym in symbols.iter_symbols()
            if sym.name.startswith(("__crc_", "__ksymtab_")) and isinstance(sym["st_shndx"], int)
        }
        exports = {}
        for name, symbol in defined.items():
            if not name.startswith("__crc_") or "__ksymtab_" + name[6:] not in defined:
                continue
            index, offset = symbol["st_shndx"], symbol["st_value"]
            section = elf.get_section(index)
            if section.name not in ("__kcrctab", "__kcrctab_gpl", "__kcrctab_gpl_future"):
                continue
            if offset % 4 or offset + 4 > section["sh_size"]:
                continue
            if any(offset <= relocation < offset + 4 for relocation in offsets[index]):
                continue
            word = section.data()[offset:offset + 4]
            exports[name[6:]] = (f"{int.from_bytes(word, 'little'):08x}", section.name)
        return depends, exports


def compare(root: Path, modules: list[dict]) -> tuple[list[dict], list[dict]]:
    verified, unresolved = [], []
    for item in modules:
        if not item["missing_symbols"]:
            continue
        importer = item["module"]
        path = stock_path(root, importer)
        consumer = parse_module(path, importer)
        if consumer["sha256"] != item["stock_sha256"]:
            raise ValueError(f"{importer}: stock artifact hash mismatch")
        dependencies, _ = read_dependencies_and_exports(path)
        providers = {}
        for name in dependencies:
            provider = stock_path(root, name)
            if provider.is_file():
                providers[name] = (provider, read_dependencies_and_exports(provider)[1])
        for symbol in item["missing_symbols"]:
            expected = f"{int(consumer['versions'][symbol], 16):08x}"
            exporters = [name for name, (_, flags) in providers.items() if symbol in flags]
            matching = [name for name in exporters if providers[name][1][symbol][0] == expected]
            identity = {"importer": importer, "symbol": symbol, "crc32": expected}
            if len(exporters) == len(matching) == 1:
                name = matching[0]
                provider, symbols = providers[name]
                verified.append({
                    **identity,
                    "provider": name,
                    "provider_stock_sha256": hashlib.sha256(provider.read_bytes()).hexdigest(),
                    "provider_crc_section": symbols[symbol][1],
                })
            else:
                unresolved.append({
                    **identity,
                    "declared_dependencies": dependencies,
                    "exporters_in_local_declared_dependencies": exporters,
                    "matching_exporters": matching,
                })
    return verified, unresolved


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock-root", type=Path, required=True)
    parser.add_argument("--gap-report", type=Path, required=True,
                        help="JSON output from audit_gki_symvers_stock.py")
    args = parser.parse_args()
    try:
        gaps = json.loads(args.gap_report.read_text(encoding="utf-8"))
        verified, unresolved = compare(args.stock_root.resolve(), gaps["modules"])
        if len(verified) + len(unresolved) != gaps["summary"]["missing_import_entries"]:
            raise ValueError("the gap total does not match the supplied report")
    except (AuditError, OSError, ValueError, KeyError, TypeError) as error:
        print(f"Stock export comparison incomplete: {error}", file=sys.stderr)
        return 3
    print(json.dumps({
        "covered_import_entries": len(verified),
        "unresolved_import_entries": len(unresolved),
        "verified": verified,
        "unresolved": unresolved,
    }, indent=2))
    return 3 if unresolved else 0


if __name__ == "__main__":
    sys.exit(main())
