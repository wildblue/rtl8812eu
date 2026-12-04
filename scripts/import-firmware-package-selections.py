#!/usr/bin/env python3
"""Import the installed package selections recorded in the matching GL firmware rootfs."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 4:
    raise SystemExit("usage: import-firmware-package-selections.py OPKG_STATUS OPENWRT_CONFIG PACKAGE_LIST")

status_path, config_path, list_path = map(Path, sys.argv[1:])
text = status_path.read_text(encoding="utf-8", errors="replace")
packages = set()
# These firmware packages are installed in the rootfs inventory, but their
# kernel Kconfig requirements contradict the owner-captured running kernel
# config (CONFIG_WIREGUARD=n). Keep them in the inventory report, but do not
# let them override the kernel ABI inputs used for this external-module build.
KERNEL_CONFIG_SELECTION_EXCLUSIONS = {"kmod-wireguard", "wireguard-tools"}

for paragraph in re.split(r"\n\s*\n", text):
    fields = {}
    for line in paragraph.splitlines():
        if ": " in line and not line[:1].isspace():
            key, value = line.split(": ", 1)
            fields[key] = value
    name = fields.get("Package", "")
    state = fields.get("Status", "")
    if name and re.fullmatch(r"[A-Za-z0-9+_.-]+", name) and state.startswith("install ") and state.endswith(" installed"):
        packages.add(name)

if not packages:
    raise SystemExit(f"No installed package records found in {status_path}")

config = config_path.read_text(encoding="utf-8")
with config_path.open("a", encoding="utf-8") as output:
    output.write("\n# Installed package selections recovered from the matching GL.iNet firmware rootfs.\n")
    for name in sorted(packages - KERNEL_CONFIG_SELECTION_EXCLUSIONS):
        output.write(f"CONFIG_PACKAGE_{name}=y\n")

list_path.write_text("".join(f"{name}\n" for name in sorted(packages)), encoding="utf-8")
print(f"Imported {len(packages - KERNEL_CONFIG_SELECTION_EXCLUSIONS)} installed package selections from {status_path}")
print("Kept in inventory but excluded from kernel config selection: " + ", ".join(sorted(packages & KERNEL_CONFIG_SELECTION_EXCLUSIONS)))
print(f"Package inventory written to {list_path}")

# Archive extraction is handled by the workflow; this parser only reads opkg status.
