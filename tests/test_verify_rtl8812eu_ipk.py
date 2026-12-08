import importlib.util
import io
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


def make_tar_gz(files):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:gz") as archive:
        for name, payload in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    return stream.getvalue()


def make_ipk(module_bytes):
    control = b"Package: kmod-rtl8812eu\nVersion: 5.15.0.1-1\nArchitecture: mips_24kc\nDepends: kernel (= 5.10.176-1-bcd3946ab03a646ea54610bdb622252d), kmod-usb-core\n"
    control_tar = make_tar_gz({"./control": control})
    data_tar = make_tar_gz({"./lib/modules/5.10.176/8812eu.ko": module_bytes})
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


class VerifyIPKTests(unittest.TestCase):
    def test_reads_openwrt_ipk_control_and_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            ipk = Path(tmp) / "driver.ipk"
            ipk.write_bytes(make_ipk(b"module"))
            fields, data = VERIFY.read_control(ipk)
            self.assertEqual(fields["Architecture"], "mips_24kc")
            self.assertIn("bcd3946ab03a646ea54610bdb622252d", fields["Depends"])
            self.assertTrue(data.startswith(b"\x1f\x8b"))

    def test_accepts_exact_kernel_dependency(self):
        VERIFY.verify_kernel_dependency(
            "kernel (= 5.10.176-1-bcd3946ab03a646ea54610bdb622252d), kmod-usb-core",
            "5.10.176-1-bcd3946ab03a646ea54610bdb622252d",
        )

    def test_rejects_wrong_kernel_abi(self):
        with self.assertRaises(ValueError):
            VERIFY.verify_kernel_dependency(
                "kernel (= 5.10.176-1-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa)",
                "5.10.176-1-bcd3946ab03a646ea54610bdb622252d",
            )

    def test_accepts_mips32_big_endian_elf(self):
        VERIFY.verify_elf_header(
            "  Class: ELF32\n  Data: 2's complement, big endian\n  Machine: MIPS R3000"
        )

    def test_rejects_little_endian_elf(self):
        with self.assertRaises(ValueError):
            VERIFY.verify_elf_header(
                "  Class: ELF32\n  Data: 2's complement, little endian\n  Machine: MIPS R3000"
            )

    def test_full_verification_matches_embedded_module(self):
        with tempfile.TemporaryDirectory() as tmp:
            ipk = Path(tmp) / "driver.ipk"
            module = Path(tmp) / "8812eu.ko"
            module.write_bytes(b"identical module payload")
            ipk.write_bytes(make_ipk(module.read_bytes()))
            args = SimpleNamespace(
                ipk=str(ipk),
                module=str(module),
                expected_kernel="5.10.176-1-bcd3946ab03a646ea54610bdb622252d",
                arch="mips_24kc",
                readelf="readelf",
                modinfo="modinfo",
            )
            readelf = subprocess.CompletedProcess(
                ["readelf"], 0,
                "  Class: ELF32\n  Data: 2's complement, big endian\n  Machine: MIPS R3000\n",
                "",
            )
            modinfo = subprocess.CompletedProcess(
                ["modinfo"], 0, "5.10.176 SMP mod_unload MIPS\n", ""
            )
            with mock.patch.object(VERIFY.subprocess, "run", side_effect=[readelf, modinfo]):
                report = VERIFY.verify(args)
            self.assertEqual(report["result"], "verified")
            self.assertTrue(report["embedded_module_matches"])
            self.assertEqual(report["architecture"], "mips_24kc")



    def test_rejects_wrong_package_architecture(self):
        with tempfile.TemporaryDirectory() as tmp:
            ipk = Path(tmp) / "driver.ipk"
            module = Path(tmp) / "8812eu.ko"
            module.write_bytes(b"module")
            ipk.write_bytes(make_ipk(module.read_bytes()))
            args = SimpleNamespace(
                ipk=str(ipk), module=str(module),
                expected_kernel="5.10.176-1-bcd3946ab03a646ea54610bdb622252d",
                arch="arm_cortex-a7", readelf="readelf", modinfo="modinfo",
            )
            with self.assertRaises(ValueError):
                VERIFY.verify(args)

    def test_rejects_embedded_module_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            ipk = Path(tmp) / "driver.ipk"
            module = Path(tmp) / "8812eu.ko"
            module.write_bytes(b"standalone module")
            ipk.write_bytes(make_ipk(b"different embedded module"))
            args = SimpleNamespace(
                ipk=str(ipk), module=str(module),
                expected_kernel="5.10.176-1-bcd3946ab03a646ea54610bdb622252d",
                arch="mips_24kc", readelf="readelf", modinfo="modinfo",
            )
            with self.assertRaisesRegex(ValueError, "differs"):
                VERIFY.verify(args)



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

    def test_rejects_wrong_vermagic(self):
        with tempfile.TemporaryDirectory() as tmp:
            ipk = Path(tmp) / "driver.ipk"
            module = Path(tmp) / "8812eu.ko"
            module.write_bytes(b"identical module payload")
            ipk.write_bytes(make_ipk(module.read_bytes()))
            args = SimpleNamespace(
                ipk=str(ipk), module=str(module),
                expected_kernel="5.10.176-1-bcd3946ab03a646ea54610bdb622252d",
                arch="mips_24kc", readelf="readelf", modinfo="modinfo",
            )
            readelf = subprocess.CompletedProcess(
                ["readelf"], 0,
                "  Class: ELF32\n  Data: 2's complement, big endian\n  Machine: MIPS R3000\n",
                "",
            )
            modinfo = subprocess.CompletedProcess(
                ["modinfo"], 0, "5.4.0 SMP mod_unload MIPS\n", ""
            )
            with mock.patch.object(VERIFY.subprocess, "run", side_effect=[readelf, modinfo]):
                with self.assertRaisesRegex(ValueError, "vermagic"):
                    VERIFY.verify(args)


if __name__ == "__main__":
    unittest.main()
