#!/usr/bin/env python3
"""Check internal ARM64 relocations against the module's allocated data sections."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path

from elftools.common.exceptions import ELFError
from elftools.elf.constants import SH_FLAGS
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection


# AArch64 static relocation numbers from arch/arm64/include/asm/elf.h.
# A zero access width denotes forming an address. A pointer one past a
# populated section can be valid. A load or store must fit in the section.
RELOCATIONS = {
    257: ("R_AARCH64_ABS64", 0),
    274: ("R_AARCH64_ADR_PREL_LO21", 0),
    277: ("R_AARCH64_ADD_ABS_LO12_NC", 0),
    278: ("R_AARCH64_LDST8_ABS_LO12_NC", 1),
    284: ("R_AARCH64_LDST16_ABS_LO12_NC", 2),
    285: ("R_AARCH64_LDST32_ABS_LO12_NC", 4),
    286: ("R_AARCH64_LDST64_ABS_LO12_NC", 8),
    299: ("R_AARCH64_LDST128_ABS_LO12_NC", 16),
}
STORAGE_SECTIONS = (".data", ".bss", ".rodata", ".codetag.alloc_tags")


def inspect(path: Path) -> dict:
    data = path.read_bytes()
    elf = ELFFile(io.BytesIO(data))
    if not (
        elf.elfclass == 64
        and elf.little_endian
        and elf["e_machine"] == "EM_AARCH64"
        and elf["e_type"] == "ET_REL"
    ):
        raise ValueError("expected a little-endian ARM64 relocatable ELF")

    checked = 0
    violations = []
    for relocations in elf.iter_sections():
        if not isinstance(relocations, RelocationSection):
            continue
        source = elf.get_section(relocations["sh_info"])
        if not source["sh_flags"] & SH_FLAGS.SHF_ALLOC:
            continue
        if not relocations.is_RELA():
            raise ValueError("expected explicit addends in allocated ARM64 relocations")
        symbols = elf.get_section(relocations["sh_link"])
        for relocation in relocations.iter_relocations():
            spec = RELOCATIONS.get(relocation["r_info_type"])
            if spec is None:
                continue
            symbol = symbols.get_symbol(relocation["r_info_sym"])
            index = symbol["st_shndx"]
            if not isinstance(index, int):
                continue
            target = elf.get_section(index)
            if not target["sh_flags"] & SH_FLAGS.SHF_ALLOC:
                continue
            if not any(
                target.name == name or target.name.startswith(name + ".")
                for name in STORAGE_SECTIONS
            ):
                continue

            checked += 1
            name, width = spec
            size = target["sh_size"]
            offset = symbol["st_value"] + relocation["r_addend"]
            if size == 0 or offset < 0 or offset + width > size:
                violations.append(
                    {
                        "relocation": name,
                        "source_section": source.name,
                        "source_offset": relocation["r_offset"],
                        "target_symbol": symbol.name or None,
                        "target_section": target.name,
                        "target_size": size,
                        "target_offset": offset,
                        "access_bytes": width,
                    }
                )

    return {
        "module": path.name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "checked_relocations": checked,
        "violations": violations,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", type=Path, nargs="+")
    args = parser.parse_args()
    modules = []
    errors = []

    for path in args.modules:
        try:
            modules.append(inspect(path))
        except (OSError, ELFError, ValueError) as exc:
            errors.append({"module": path.name, "error": str(exc)})

    if errors:
        decision, code = "INPUT_ERROR", 3
    elif any(module["violations"] for module in modules):
        decision, code = "OUT_OF_SECTION_STORAGE_REFERENCE", 2
    else:
        decision, code = "STORAGE_REFERENCES_IN_BOUNDS", 0
    print(json.dumps({"decision": decision, "modules": modules, "errors": errors}, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
