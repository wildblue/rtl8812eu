import hashlib
import importlib.util
import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("verify_ipk", ROOT / "scripts" / "verify-rtl8812eu-ipk.py")
VERIFY = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VERIFY
SPEC.loader.exec_module(VERIFY)

EXPECTED_KERNEL = "5.10.176-1-bcd3946ab03a646ea54610bdb622252d"
EXPECTED_VERMAGIC = "5.10.176 SMP mod_unload MIPS32_R2 32BIT"
EXPECTED_VERSION = "5.15.0.1-1"


def make_tar_gz(files):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:gz") as archive:
        for name, payload in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    return stream.getvalue()


def make_ipk(module_bytes, *, version=EXPECTED_VERSION, arch="mips_24kc",
             depends=None, extra_control="", module_paths=None):
    if depends is None:
        depends = f"kernel (= {EXPECTED_KERNEL}), kmod-usb-core, kmod-cfg80211"
    control = (
        f"Package: kmod-rtl8812eu\nVersion: {version}\nArchitecture: {arch}\n"
        f"Depends: {depends}\n{extra_control}"
    ).encode()
    control_tar = make_tar_gz({"./control": control})
    if module_paths is None:
        module_paths = {"./lib/modules/5.10.176/8812eu.ko": module_bytes}
    data_tar = make_tar_gz(module_paths)
    outer = io.BytesIO()
    with tarfile.open(fileobj=outer, mode="w:gz") as archive:
        for name, payload in {
            "./debian-binary": b"2.0\n",
            "./control.tar.gz": control_tar,
            "./data.tar.gz": data_tar,
        }.items():
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    return outer.getvalue()


def make_provenance(ipk, module, **overrides):
    data = {
        "repository": "wildblue/rtl8812eu",
        "workflow_path": ".github/workflows/build-glinet-sdk-rtl8812eu.yml",
        "run_id": 123456789,
        "run_attempt": 1,
        "run_url": "https://github.com/wildblue/rtl8812eu/actions/runs/123456789",
        "branch": "work/package-verification",
        "commit_sha": "1" * 40,
        "driver_source_sha": "2" * 40,
        "openwrt_source_sha": "3" * 40,
        "gl_builder_sha": "4" * 40,
        "sdk_sha256": "a" * 64,
        "expected_kernel_package": EXPECTED_KERNEL,
        "architecture": "mips_24kc",
        "toolchain": "mips-openwrt-linux-musl-gcc 11.2.0",
        "package_sha256": hashlib.sha256(ipk).hexdigest(),
        "module_sha256": hashlib.sha256(module).hexdigest(),
        "verifier_version": VERIFY.VERIFIER_VERSION,
    }
    data.update(overrides)
    return data


def make_args(tmp, ipk, module, provenance, **overrides):
    path = Path(tmp) / "provenance.json"
    path.write_text(json.dumps(provenance), encoding="utf-8")
    values = dict(
        ipk=str(Path(tmp) / "driver.ipk"),
        module=str(Path(tmp) / "8812eu.ko"),
        expected_kernel=EXPECTED_KERNEL,
        expected_package_version=EXPECTED_VERSION,
        expected_vermagic=EXPECTED_VERMAGIC,
        provenance=str(path),
        expected_commit="1" * 40,
        expected_workflow_path=".github/workflows/build-glinet-sdk-rtl8812eu.yml",
        expected_sdk_sha256="a" * 64,
        arch="mips_24kc",
        required_package_dependency=["kmod-usb-core", "kmod-cfg80211"],
        required_module_dependency=["cfg80211", "usbcore"],
        required_usb_alias=["usb:v0BDAp8812*"],
        readelf="readelf",
        modinfo="modinfo",
    )
    values.update(overrides)
    return SimpleNamespace(**values)


def mocked_tool_results(vermagic=EXPECTED_VERMAGIC, depends="cfg80211,usbcore",
                        aliases="usb:v0BDAp8812d*\n"):
    return [
        subprocess.CompletedProcess(["readelf"], 0,
            "  Class: ELF32\n  Data: 2's complement, big endian\n  Machine: MIPS R3000\n", ""),
        subprocess.CompletedProcess(["modinfo"], 0, vermagic + "\n", ""),
        subprocess.CompletedProcess(["modinfo"], 0, depends + "\n", ""),
        subprocess.CompletedProcess(["modinfo"], 0, aliases, ""),
    ]


class VerifyIPKTests(unittest.TestCase):
    def prepare(self, tmp, *, version=EXPECTED_VERSION, arch="mips_24kc",
                depends=None, extra_control="", module_paths=None, provenance_overrides=None):
        module_bytes = b"identical module payload"
        ipk_bytes = make_ipk(module_bytes, version=version, arch=arch, depends=depends,
                             extra_control=extra_control, module_paths=module_paths)
        ipk = Path(tmp) / "driver.ipk"
        module = Path(tmp) / "8812eu.ko"
        ipk.write_bytes(ipk_bytes)
        module.write_bytes(module_bytes)
        provenance = make_provenance(ipk_bytes, module_bytes, **(provenance_overrides or {}))
        args = make_args(tmp, ipk, module, provenance)
        return args

    def test_reads_openwrt_22_03_tar_ipk(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp)
            fields, data = VERIFY.read_control(Path(args.ipk))
            self.assertEqual(fields["Architecture"], "mips_24kc")
            self.assertIn(EXPECTED_KERNEL, fields["Depends"])
            self.assertTrue(data.startswith(b"\x1f\x8b"))

    def test_accepts_exact_kernel_dependency(self):
        VERIFY.verify_kernel_dependency(
            f"kernel (= {EXPECTED_KERNEL}), kmod-usb-core", EXPECTED_KERNEL
        )

    def test_rejects_wrong_kernel_abi(self):
        with self.assertRaises(ValueError):
            VERIFY.verify_kernel_dependency(
                "kernel (= 5.10.176-1-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", EXPECTED_KERNEL
            )

    def test_rejects_duplicate_required_control_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp, extra_control="Architecture: arm_cortex-a7\n")
            with self.assertRaisesRegex(ValueError, "Duplicate required control field"):
                VERIFY.read_control(Path(args.ipk))

    def test_rejects_wrong_package_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp, version="5.15.0.1-2")
            with mock.patch.object(VERIFY.subprocess, "run", side_effect=mocked_tool_results()):
                with self.assertRaisesRegex(ValueError, "package version"):
                    VERIFY.verify(args)

    def test_rejects_missing_required_package_dependency(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp, depends=f"kernel (= {EXPECTED_KERNEL}), kmod-usb-core")
            with self.assertRaisesRegex(ValueError, "missing required dependencies"):
                VERIFY.verify(args)

    def test_rejects_wrong_package_architecture(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp, arch="arm_cortex-a7")
            with self.assertRaisesRegex(ValueError, "architecture"):
                VERIFY.verify(args)

    def test_accepts_mips32_big_endian_elf(self):
        VERIFY.verify_elf_header(
            "  Class: ELF32\n  Data: 2's complement, big endian\n  Machine: MIPS R3000"
        )

    def test_rejects_little_endian_elf(self):
        with self.assertRaises(ValueError):
            VERIFY.verify_elf_header(
                "  Class: ELF32\n  Data: 2's complement, little endian\n  Machine: MIPS R3000"
            )

    def test_rejects_elf64(self):
        with self.assertRaises(ValueError):
            VERIFY.verify_elf_header(
                "  Class: ELF64\n  Data: 2's complement, big endian\n  Machine: MIPS R3000"
            )

    def test_rejects_non_mips_machine(self):
        with self.assertRaises(ValueError):
            VERIFY.verify_elf_header(
                "  Class: ELF32\n  Data: 2's complement, big endian\n  Machine: ARM"
            )

    def test_rejects_missing_or_duplicate_embedded_module(self):
        for paths in ({}, {
            "./lib/modules/5.10.176/8812eu.ko": b"one",
            "./lib/modules/5.10.176/extra/8812eu.ko": b"two",
        }):
            with self.subTest(paths=paths), tempfile.TemporaryDirectory() as tmp:
                args = self.prepare(tmp, module_paths=paths)
                with self.assertRaisesRegex(ValueError, "exactly one"):
                    VERIFY.verify(args)

    def test_full_verification_checks_exact_vermagic_dependencies_and_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp)
            with mock.patch.object(VERIFY.subprocess, "run", side_effect=mocked_tool_results()):
                report = VERIFY.verify(args)
            self.assertEqual(report["result"], "verified")
            self.assertEqual(report["module_vermagic"], EXPECTED_VERMAGIC)
            self.assertEqual(report["module_dependencies"], ["cfg80211", "usbcore"])
            self.assertTrue(report["embedded_module_matches"])
            self.assertEqual(report["architecture"], "mips_24kc")
            self.assertEqual(report["provenance"]["commit_sha"], "1" * 40)

    def test_rejects_vermagic_that_only_matches_kernel_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp)
            with mock.patch.object(VERIFY.subprocess, "run",
                                   side_effect=mocked_tool_results(vermagic="5.10.176 SMP")):
                with self.assertRaisesRegex(ValueError, "vermagic differs"):
                    VERIFY.verify(args)

    def test_rejects_missing_required_module_dependency(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp)
            with mock.patch.object(VERIFY.subprocess, "run",
                                   side_effect=mocked_tool_results(depends="usbcore")):
                with self.assertRaisesRegex(ValueError, "missing required dependencies"):
                    VERIFY.verify(args)

    def test_rejects_missing_required_usb_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp)
            with mock.patch.object(VERIFY.subprocess, "run",
                                   side_effect=mocked_tool_results(aliases="")):
                with self.assertRaisesRegex(ValueError, "USB alias"):
                    VERIFY.verify(args)

    def test_rejects_provenance_commit_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp, provenance_overrides={"commit_sha": "f" * 40})
            with self.assertRaisesRegex(ValueError, "commit does not match"):
                VERIFY.verify_provenance(Path(args.provenance), args,
                    hashlib.sha256(Path(args.ipk).read_bytes()).hexdigest(),
                    hashlib.sha256(Path(args.module).read_bytes()).hexdigest())

    def test_rejects_provenance_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp, provenance_overrides={"package_sha256": "b" * 64})
            with self.assertRaisesRegex(ValueError, "package_sha256"):
                VERIFY.verify_provenance(Path(args.provenance), args,
                    hashlib.sha256(Path(args.ipk).read_bytes()).hexdigest(),
                    hashlib.sha256(Path(args.module).read_bytes()).hexdigest())

    def test_rejects_invalid_provenance_run_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.prepare(tmp, provenance_overrides={"run_url": "https://example.com/run"})
            with self.assertRaisesRegex(ValueError, "run URL"):
                VERIFY.verify_provenance(Path(args.provenance), args,
                    hashlib.sha256(Path(args.ipk).read_bytes()).hexdigest(),
                    hashlib.sha256(Path(args.module).read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
