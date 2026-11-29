#!/usr/bin/env python3
"""Compare Linux module symbol-version CRCs between a candidate and a reference .ko.

The reference should be the stock module from the same target family. A match is
only a comparison to that reference; it does not prove source equivalence or
replace validation against the exact running kernel build metadata.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MODULE_NAME_LEN = 56
MACHINE_NAMES = {183: "AArch64", 62: "x86_64", 40: "ARM", 3: "x86"}
TYPE_NAMES = {1: "ET_REL", 2: "ET_EXEC", 3: "ET_DYN", 4: "ET_CORE"}


class AuditError(Exception):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def c_string(data: bytes, offset: int) -> str:
    if offset < 0 or offset >= len(data):
        raise AuditError("string-table offset is out of bounds")
    end = data.find(b"\0", offset)
    if end < 0:
        raise AuditError("unterminated string-table value")
    return data[offset:end].decode("utf-8", "replace")


def section_bytes(data: bytes, section: dict[str, Any]) -> bytes:
    start, size = section["offset"], section["size"]
    if start < 0 or size < 0 or start + size > len(data):
        raise AuditError(f"section {section['name']} is outside the file")
    return data[start : start + size]


def parse_module(path: Path, label: str) -> dict[str, Any]:
    data = path.read_bytes()
    if len(data) < 64 or data[:4] != b"\x7fELF":
        raise AuditError(f"{label}: not a supported ELF module")
    elf_class, encoding = data[4], data[5]
    if elf_class not in (1, 2) or encoding not in (1, 2):
        raise AuditError(f"{label}: unsupported ELF class or byte order")
    endian = "<" if encoding == 1 else ">"
    word_size = 4 if elf_class == 1 else 8

    if elf_class == 2:
        header = struct.unpack_from(endian + "HHIQQQIHHHHHH", data, 16)
        shoff, shentsize, shnum, shstrndx = header[5], header[10], header[11], header[12]
        sh_fmt, required_shentsize = endian + "IIQQQQIIQQ", 64
    else:
        header = struct.unpack_from(endian + "HHIIIIIHHHHHH", data, 16)
        shoff, shentsize, shnum, shstrndx = header[5], header[10], header[11], header[12]
        sh_fmt, required_shentsize = endian + "IIIIIIIIII", 40

    e_type, machine, flags = header[0], header[1], header[6]
    if shentsize < required_shentsize or shnum == 0 or shstrndx >= shnum:
        raise AuditError(f"{label}: unsupported or malformed section table")
    if shoff + shentsize * shnum > len(data):
        raise AuditError(f"{label}: section table is outside the file")

    raw_sections = [
        struct.unpack_from(sh_fmt, data, shoff + i * shentsize)
        for i in range(shnum)
    ]
    names_header = raw_sections[shstrndx]
    names_section = {
        "name": ".shstrtab",
        "offset": names_header[4],
        "size": names_header[5],
    }
    section_name_data = section_bytes(data, names_section)
    sections: dict[str, dict[str, Any]] = {}
    for raw in raw_sections:
        name = c_string(section_name_data, raw[0]) if raw[0] else ""
        if not name:
            continue
        if name in sections:
            raise AuditError(f"{label}: duplicate ELF section name {name}")
        sections[name] = {
            "name": name,
            "type": raw[1],
            "offset": raw[4],
            "size": raw[5],
            "link": raw[6],
            "entry_size": raw[9],
        }

    modinfo: dict[str, str] = {}
    if ".modinfo" in sections:
        for item in section_bytes(data, sections[".modinfo"]).split(b"\0"):
            if b"=" in item:
                key, value = item.split(b"=", 1)
                modinfo[key.decode("utf-8", "replace")] = value.decode("utf-8", "replace")

    versions: dict[str, str] = {}
    version_format: str | None = None
    ext_names = sections.get("__version_ext_names")
    ext_crcs = sections.get("__version_ext_crcs")
    classic = sections.get("__versions")
    if ext_names or ext_crcs:
        if not ext_names or not ext_crcs:
            raise AuditError(f"{label}: incomplete extended modversion sections")
        symbol_names = [
            item.decode("utf-8", "replace")
            for item in section_bytes(data, ext_names).split(b"\0")
            if item
        ]
        crc_data = section_bytes(data, ext_crcs)
        if len(crc_data) % 4 or len(crc_data) // 4 != len(symbol_names):
            raise AuditError(f"{label}: extended modversion name/CRC counts disagree")
        crc_values = [
            struct.unpack_from(endian + "I", crc_data, i)[0]
            for i in range(0, len(crc_data), 4)
        ]
        versions = {name: f"{crc:08x}" for name, crc in zip(symbol_names, crc_values)}
        version_format = "extended"
    elif classic:
        stride = ((word_size + MODULE_NAME_LEN + word_size - 1) // word_size) * word_size
        payload = section_bytes(data, classic)
        if len(payload) % stride:
            raise AuditError(f"{label}: __versions length is not a whole number of entries")
        crc_fmt = endian + ("Q" if word_size == 8 else "I")
        for offset in range(0, len(payload), stride):
            crc = struct.unpack_from(crc_fmt, payload, offset)[0]
            name_bytes = payload[offset + word_size : offset + word_size + MODULE_NAME_LEN]
            name = name_bytes.split(b"\0", 1)[0].decode("utf-8", "replace")
            if not name:
                continue
            if name in versions and versions[name] != f"{crc:0{word_size * 2}x}":
                raise AuditError(f"{label}: duplicate version entry for {name}")
            versions[name] = f"{crc:0{word_size * 2}x}"
        version_format = "classic"
    else:
        version_format = "absent"

    return {
        "label": label,
        "sha256": sha256_bytes(data),
        "bytes": len(data),
        "elf_class_bits": 32 if elf_class == 1 else 64,
        "byte_order": "little" if encoding == 1 else "big",
        "elf_type": TYPE_NAMES.get(e_type, f"ET_{e_type}"),
        "machine": MACHINE_NAMES.get(machine, f"EM_{machine}"),
        "machine_id": machine,
        "flags": flags,
        "module_name": modinfo.get("name"),
        "vermagic": modinfo.get("vermagic"),
        "version_format": version_format,
        "version_entry_count": len(versions),
        "versions": versions,
    }


def audit(candidate: dict[str, Any], reference: dict[str, Any]) -> dict[str, Any]:
    candidate_versions = candidate["versions"]
    reference_versions = reference["versions"]
    common = sorted(candidate_versions.keys() & reference_versions.keys())
    mismatches = [
        {
            "symbol": symbol,
            "candidate_crc": candidate_versions[symbol],
            "reference_crc": reference_versions[symbol],
        }
        for symbol in common
        if candidate_versions[symbol] != reference_versions[symbol]
    ]
    candidate_only = sorted(candidate_versions.keys() - reference_versions.keys())
    reference_only = sorted(reference_versions.keys() - candidate_versions.keys())

    identity_matches = all(
        candidate[key] == reference[key]
        for key in ("elf_class_bits", "byte_order", "machine")
    )
    if not identity_matches or mismatches:
        decision = "INCOMPATIBLE_WITH_REFERENCE_ABI"
    elif not candidate_versions or candidate_only:
        decision = "UNKNOWN"
    else:
        decision = "MATCHES_REFERENCE_ABI"

    candidate_module_layout = candidate_versions.get("module_layout")
    reference_module_layout = reference_versions.get("module_layout")
    return {
        "decision": decision,
        "identity_matches": identity_matches,
        "candidate_version_entries": len(candidate_versions),
        "reference_version_entries": len(reference_versions),
        "shared_symbol_count": len(common),
        "crc_match_count": len(common) - len(mismatches),
        "crc_mismatch_count": len(mismatches),
        "candidate_only_symbol_count": len(candidate_only),
        "candidate_only_symbols": candidate_only,
        "reference_only_symbol_count": len(reference_only),
        "reference_only_symbols": reference_only,
        "module_layout": {
            "candidate_crc": candidate_module_layout,
            "reference_crc": reference_module_layout,
            "matches": (
                candidate_module_layout is not None
                and candidate_module_layout == reference_module_layout
            ),
        },
        "crc_mismatches": mismatches,
        "vermagic_matches": (
            candidate["vermagic"] is not None
            and candidate["vermagic"] == reference["vermagic"]
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--candidate-label", default=None)
    parser.add_argument("--reference-label", default=None)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    candidate_label = args.candidate_label or args.candidate.name
    reference_label = args.reference_label or args.reference.name
    try:
        candidate = parse_module(args.candidate, candidate_label)
        reference = parse_module(args.reference, reference_label)
    except (OSError, AuditError, struct.error) as exc:
        print(f"audit error: {exc}", file=sys.stderr)
        return 1

    result = {
        "schema": "nx809j.module-kmi-compatibility-audit.v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "tool": {
            "name": "audit_module_kmi_compatibility.py",
            "version": "1.0.0",
            "source_sha256": sha256_bytes(Path(__file__).read_bytes()),
        },
        "candidate": {key: value for key, value in candidate.items() if key != "versions"},
        "reference": {key: value for key, value in reference.items() if key != "versions"},
        "comparison": audit(candidate, reference),
        "scope": (
            "Compares ELF identity and per-symbol modversion CRCs in these two modules. "
            "MATCHES_REFERENCE_ABI is only agreement with the supplied reference .ko; "
            "it does not prove semantic equivalence or compatibility with an independently "
            "identified running kernel."
        ),
    }
    encoded = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        if args.output.exists():
            print(f"audit error: refusing to overwrite {args.output}", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    decision = result["comparison"]["decision"]
    return 2 if decision == "INCOMPATIBLE_WITH_REFERENCE_ABI" else 3 if decision == "UNKNOWN" else 0


if __name__ == "__main__":
    raise SystemExit(main())
