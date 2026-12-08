#!/usr/bin/env python3
"""Fail-closed verification for the GL-AR300M NAND RTL8812EU OpenWrt IPK."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import io
import json
import re
import subprocess
import tarfile
from pathlib import Path
from typing import Any

VERIFIER_VERSION = "1.1.0"
REPOSITORY = "wildblue/rtl8812eu"
PACKAGE_NAME = "kmod-rtl8812eu"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def normalized_member(name: str) -> str:
    return name[2:] if name.startswith("./") else name.lstrip("/")


def read_control(ipk_path: Path) -> tuple[dict[str, str], bytes]:
    """Read the OpenWrt 22.03 gzip(tar(...)) IPK container, not Debian ar."""
    with tarfile.open(ipk_path, mode="r:gz") as outer:
        members = outer.getmembers()
        names = [normalized_member(member.name) for member in members]
        if len(names) != len(set(names)):
            raise ValueError("IPK outer archive contains duplicate member names")
        by_name = dict(zip(names, members))
        debian = by_name.get("debian-binary")
        if debian is None:
            raise ValueError("IPK is missing debian-binary")
        debian_file = outer.extractfile(debian)
        if debian_file is None or debian_file.read().decode("ascii", "replace").strip() != "2.0":
            raise ValueError("Not an OpenWrt 2.0 tar-based IPK")
        control_member = by_name.get("control.tar.gz")
        data_member = by_name.get("data.tar.gz")
        if control_member is None or data_member is None:
            raise ValueError("IPK is missing control.tar.gz or data.tar.gz")
        control_stream = outer.extractfile(control_member)
        data_stream = outer.extractfile(data_member)
        if control_stream is None or data_stream is None:
            raise ValueError("IPK control/data archive is unreadable")
        control_bytes = control_stream.read()
        data_bytes = data_stream.read()

    with tarfile.open(fileobj=io.BytesIO(control_bytes), mode="r:gz") as control_tar:
        control_members = [
            m for m in control_tar.getmembers()
            if m.isfile() and normalized_member(m.name) == "control"
        ]
        if len(control_members) != 1:
            raise ValueError(f"Expected exactly one control file, found {len(control_members)}")
        control_stream = control_tar.extractfile(control_members[0])
        if control_stream is None:
            raise ValueError("IPK control file is unreadable")
        control_text = control_stream.read().decode("utf-8", "strict")

    fields: dict[str, str] = {}
    current: str | None = None
    required = {"Package", "Version", "Architecture", "Depends"}
    for line in control_text.splitlines():
        if line[:1].isspace():
            if current is None:
                raise ValueError("Malformed folded control field")
            fields[current] += " " + line.strip()
            continue
        if ":" not in line:
            if line.strip():
                raise ValueError(f"Malformed control line: {line!r}")
            current = None
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if not key:
            raise ValueError("Empty control field name")
        if key in required and key in fields:
            raise ValueError(f"Duplicate required control field: {key}")
        fields[key] = value.strip()
        current = key

    missing = required - fields.keys()
    if missing:
        raise ValueError("Missing required control fields: " + ", ".join(sorted(missing)))
    return fields, data_bytes


def verify_kernel_dependency(depends: str, expected: str) -> None:
    pattern = re.compile(
        r"(?:^|,\s*)kernel\s*\(=\s*" + re.escape(expected) + r"\s*\)(?:\s*,|$)"
    )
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


def parse_dependencies(value: str) -> set[str]:
    return {item.strip() for item in value.split(",") if item.strip()}


def parse_package_dependencies(value: str) -> set[str]:
    names = set()
    for item in value.split(","):
        match = re.match(r"\\s*([A-Za-z0-9+_.-]+)", item)
        if match:
            names.add(match.group(1))
    return names


def verify_provenance(
    provenance_path: Path,
    args: argparse.Namespace,
    package_sha256: str,
    module_sha256: str,
) -> dict[str, Any]:
    try:
        provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read provenance JSON: {exc}") from exc
    if not isinstance(provenance, dict):
        raise ValueError("Provenance must be a JSON object")

    required = {
        "repository", "workflow_path", "run_id", "run_attempt", "run_url",
        "branch", "commit_sha", "driver_source_sha", "openwrt_source_sha",
        "gl_builder_sha", "sdk_sha256", "expected_kernel_package",
        "architecture", "toolchain", "package_sha256", "module_sha256",
        "verifier_version",
    }
    missing = required - provenance.keys()
    if missing:
        raise ValueError("Provenance is missing fields: " + ", ".join(sorted(missing)))

    if provenance["repository"] != REPOSITORY:
        raise ValueError("Provenance repository does not match the project")
    if provenance["workflow_path"] != args.expected_workflow_path:
        raise ValueError("Provenance workflow path does not match the expected workflow")
    if not isinstance(provenance["run_id"], int) or provenance["run_id"] <= 0:
        raise ValueError("Provenance run_id must be a positive integer")
    if not isinstance(provenance["run_attempt"], int) or provenance["run_attempt"] <= 0:
        raise ValueError("Provenance run_attempt must be a positive integer")
    expected_run_url = (
        f"https://github.com/{REPOSITORY}/actions/runs/{provenance['run_id']}"
    )
    if provenance["run_url"] != expected_run_url:
        raise ValueError("Provenance run URL does not match repository and run_id")
    for key in ("commit_sha", "driver_source_sha", "openwrt_source_sha", "gl_builder_sha"):
        if not isinstance(provenance[key], str) or not HEX40.fullmatch(provenance[key]):
            raise ValueError(f"Provenance {key} must be a full 40-character commit SHA")
    if provenance["commit_sha"] != args.expected_commit:
        raise ValueError("Provenance commit does not match the checked-out workflow commit")
    if not isinstance(provenance["sdk_sha256"], str) or not HEX64.fullmatch(provenance["sdk_sha256"]):
        raise ValueError("Provenance sdk_sha256 must be a 64-character SHA-256")
    if provenance["sdk_sha256"] != args.expected_sdk_sha256:
        raise ValueError("Provenance SDK checksum does not match the pinned SDK checksum")
    if provenance["expected_kernel_package"] != args.expected_kernel:
        raise ValueError("Provenance kernel package does not match the required target ABI")
    if provenance["architecture"] != args.arch:
        raise ValueError("Provenance architecture does not match the expected architecture")
    for key in ("branch", "toolchain", "verifier_version"):
        if not isinstance(provenance[key], str) or not provenance[key].strip():
            raise ValueError(f"Provenance {key} must be a non-empty string")
    for key, actual in (("package_sha256", package_sha256), ("module_sha256", module_sha256)):
        if not isinstance(provenance[key], str) or not HEX64.fullmatch(provenance[key]):
            raise ValueError(f"Provenance {key} must be a 64-character SHA-256")
        if provenance[key] != actual:
            raise ValueError(f"Provenance {key} does not match the actual artifact")
    if provenance["verifier_version"] != VERIFIER_VERSION:
        raise ValueError("Provenance verifier version does not match this verifier")
    return provenance


def verify(args: argparse.Namespace) -> dict[str, Any]:
    ipk = Path(args.ipk)
    module = Path(args.module)
    if not ipk.is_file() or not module.is_file():
        raise ValueError("Both the IPK and standalone module must exist")

    fields, data_bytes = read_control(ipk)
    if fields["Package"] != PACKAGE_NAME:
        raise ValueError(f"Wrong package name: {fields['Package']!r}")
    if fields["Version"] != args.expected_package_version:
        raise ValueError(
            f"Wrong package version: {fields['Version']!r}; expected {args.expected_package_version!r}"
        )
    if fields["Architecture"] != args.arch:
        raise ValueError(f"Wrong package architecture: {fields['Architecture']!r}; expected {args.arch!r}")
    verify_kernel_dependency(fields["Depends"], args.expected_kernel)
    package_dependencies = parse_package_dependencies(fields["Depends"])
    required_package_dependencies = set(args.required_package_dependency or [])
    missing_package_dependencies = required_package_dependencies - package_dependencies
    if missing_package_dependencies:
        raise ValueError("Package is missing required dependencies: " + ", ".join(sorted(missing_package_dependencies)))

    with tarfile.open(fileobj=io.BytesIO(data_bytes), mode="r:gz") as data_tar:
        module_members = [
            m for m in data_tar.getmembers()
            if m.isfile() and normalized_member(m.name).split("/")[-1] == "8812eu.ko"
        ]
        if len(module_members) != 1:
            raise ValueError(f"Expected exactly one embedded 8812eu.ko, found {len(module_members)}")
        embedded_stream = data_tar.extractfile(module_members[0])
        if embedded_stream is None:
            raise ValueError("Embedded module is unreadable")
        embedded = embedded_stream.read()

    standalone = module.read_bytes()
    if embedded != standalone:
        raise ValueError("Embedded 8812eu.ko differs from the standalone module")

    readelf = subprocess.run(
        [args.readelf, "-h", str(module)], check=True, capture_output=True, text=True
    ).stdout
    verify_elf_header(readelf)

    def modinfo(field: str) -> str:
        return subprocess.run(
            [args.modinfo, "-F", field, str(module)],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    vermagic = modinfo("vermagic")
    if vermagic != args.expected_vermagic:
        raise ValueError(
            f"Module vermagic differs: got {vermagic!r}; expected {args.expected_vermagic!r}"
        )
    module_dependencies = parse_dependencies(modinfo("depends"))
    required_dependencies = set(args.required_module_dependency or [])
    missing_dependencies = required_dependencies - module_dependencies
    if missing_dependencies:
        raise ValueError("Module is missing required dependencies: " + ", ".join(sorted(missing_dependencies)))
    aliases = [line.strip() for line in modinfo("alias").splitlines() if line.strip()]
    for pattern in args.required_usb_alias or []:
        if not any(fnmatch.fnmatchcase(alias, pattern) for alias in aliases):
            raise ValueError(f"Module is missing required USB alias pattern: {pattern}")

    package_sha = hashlib.sha256(ipk.read_bytes()).hexdigest()
    module_sha = hashlib.sha256(standalone).hexdigest()
    provenance = verify_provenance(Path(args.provenance), args, package_sha, module_sha)

    return {
        "result": "verified",
        "package": ipk.name,
        "package_name": fields["Package"],
        "package_version": fields["Version"],
        "architecture": fields["Architecture"],
        "package_dependencies": fields["Depends"],
        "package_dependency_names": sorted(package_dependencies),
        "kernel_dependency": args.expected_kernel,
        "module": module.name,
        "module_vermagic": vermagic,
        "module_dependencies": sorted(module_dependencies),
        "module_aliases": aliases,
        "embedded_module_matches": True,
        "ipk_sha256": package_sha,
        "module_sha256": module_sha,
        "provenance": provenance,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ipk", required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--expected-kernel", required=True)
    parser.add_argument("--expected-package-version", required=True)
    parser.add_argument("--expected-vermagic", required=True)
    parser.add_argument("--provenance", required=True)
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--expected-workflow-path", required=True)
    parser.add_argument("--expected-sdk-sha256", required=True)
    parser.add_argument("--arch", default="mips_24kc")
    parser.add_argument("--required-package-dependency", action="append", default=["kmod-usb-core", "kmod-cfg80211"])
    parser.add_argument("--required-module-dependency", action="append", default=[])
    parser.add_argument("--required-usb-alias", action="append", default=[])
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
