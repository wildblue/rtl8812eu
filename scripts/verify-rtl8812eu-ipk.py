#!/usr/bin/env python3
"""Verify an OpenWrt ipk and its standalone RTL8812EU module without installing it."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import tarfile
from pathlib import Path


def normalized_member(name: str) -> str:
    return name.lstrip("./")


def read_control(ipk_path: Path) -> tuple[dict[str, str], bytes]:
    with tarfile.open(ipk_path, mode="r:gz") as outer:
        members = {normalized_member(member.name): member for member in outer.getmembers()}
        debian = members.get("debian-binary")
        if debian is None or outer.extractfile(debian).read().decode().strip() != "2.0":
            raise ValueError("Not an OpenWrt 2.0 tar-based IPK")
        control_member = members.get("control.tar.gz")
        data_member = members.get("data.tar.gz")
        if control_member is None or data_member is None:
            raise ValueError("IPK is missing control.tar.gz or data.tar.gz")
        control_bytes = outer.extractfile(control_member).read()
        data_bytes = outer.extractfile(data_member).read()

    with tarfile.open(fileobj=io.BytesIO(control_bytes), mode="r:gz") as control_tar:
        control_file = next(
            (m for m in control_tar.getmembers() if normalized_member(m.name) == "control"),
            None,
        )
        if control_file is None:
            raise ValueError("IPK control archive has no control file")
        control_text = control_tar.extractfile(control_file).read().decode("utf-8", "replace")

    fields: dict[str, str] = {}
    current = None
    for line in control_text.splitlines():
        if line[:1].isspace() and current:
            fields[current] += " " + line.strip()
        elif ":" in line:
            key, value = line.split(":", 1)
            current = key.strip()
            fields[current] = value.strip()
    return fields, data_bytes


def verify_kernel_dependency(depends: str, expected: str) -> None:
    pattern = re.compile(r"(?:^|,\s*)kernel\s*\(=\s*" + re.escape(expected) + r"\s*\)(?:\s*,|$)")
    if not pattern.search(depends):
        raise ValueError(f"Kernel dependency does not exactly match {expected!r}: {depends!r}")


def verify_elf_header(output: str) -> None:
    elf_class = re.search(r"Class:\s*(.+)", output)
    data = re.search(r"Data:\s*(.+)", output)
    machine = re.search(r"Machine:\s*(.+)", output)
    if not elf_class or "ELF32" not in elf_class.group(1):
        raise ValueError("Module is not ELF32")
    if not data or "big endian" not in data.group(1).lower():
        raise ValueError("Module is not big-endian")
    if not machine or "MIPS" not in machine.group(1).upper():
        raise ValueError("Module ELF machine is not MIPS")


def verify(args: argparse.Namespace) -> dict[str, object]:
    ipk = Path(args.ipk)
    module = Path(args.module)
    if not ipk.is_file() or not module.is_file():
        raise ValueError("Both the IPK and standalone module must exist")

    fields, data_bytes = read_control(ipk)
    if fields.get("Package") != "kmod-rtl8812eu":
        raise ValueError(f"Wrong package name: {fields.get('Package')!r}")
    if fields.get("Architecture") != args.arch:
        raise ValueError(f"Wrong package architecture: {fields.get('Architecture')!r}; expected {args.arch!r}")
    verify_kernel_dependency(fields.get("Depends", ""), args.expected_kernel)

    with tarfile.open(fileobj=io.BytesIO(data_bytes), mode="r:gz") as data_tar:
        module_members = [
            m for m in data_tar.getmembers()
            if m.isfile() and normalized_member(m.name).endswith("/8812eu.ko")
        ]
        if len(module_members) != 1:
            raise ValueError(f"Expected exactly one embedded 8812eu.ko, found {len(module_members)}")
        embedded = data_tar.extractfile(module_members[0]).read()

    standalone = module.read_bytes()
    if embedded != standalone:
        raise ValueError("Embedded 8812eu.ko differs from the standalone module")

    readelf = subprocess.run(
        [args.readelf, "-h", str(module)], check=True, capture_output=True, text=True
    ).stdout
    verify_elf_header(readelf)
    vermagic = subprocess.run(
        [args.modinfo, "-F", "vermagic", str(module)], check=True, capture_output=True, text=True
    ).stdout.strip()
    if not vermagic.startswith("5.10.176 "):
        raise ValueError(f"Unexpected module vermagic: {vermagic!r}")

    def sha256(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    return {
        "result": "verified",
        "package": ipk.name,
        "package_version": fields.get("Version"),
        "architecture": fields["Architecture"],
        "kernel_dependency": args.expected_kernel,
        "module": module.name,
        "module_vermagic": vermagic,
        "embedded_module_matches": True,
        "ipk_sha256": sha256(ipk.read_bytes()),
        "module_sha256": sha256(standalone),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ipk", required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--expected-kernel", required=True)
    parser.add_argument("--arch", default="mips_24kc")
    parser.add_argument("--readelf", default="readelf")
    parser.add_argument("--modinfo", default="modinfo")
    args = parser.parse_args()
    try:
        report = verify(args)
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        print(json.dumps({"result": "rejected", "reason": str(exc)}, indent=2))
        return 1
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
