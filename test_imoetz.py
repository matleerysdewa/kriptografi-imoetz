"""Uji pemulihan normal, sandi keliru, dan perbandingan dua dokumen sah."""
import unittest
from pathlib import Path
from imoetz import digest, encrypt, decrypt, identify

ROOT = Path(__file__).resolve().parent


class UjiFile(unittest.TestCase):
    def test_pemulihan(self):
        for mode in ("CBC", "GCM"):
            for data in (b"", bytes(range(16)), (ROOT / "demo/Jadwal-A.docx").read_bytes()):
                with self.subTest(mode=mode, size=len(data)):
                    package, _ = encrypt(data, "Sandi uji åÇé", mode)
                    self.assertEqual(identify(package), mode)
                    self.assertEqual(decrypt(package, "Sandi uji åÇé", digest(data))[0], data)
                    size = 51 + len(data) if mode == "GCM" else 39 + (len(data)//16+1)*16
                    self.assertEqual(len(package), size)

    def test_dua_versi(self):
        a, b = ((ROOT / f"demo/Jadwal-{v}.docx").read_bytes() for v in "AB")
        for mode in ("CBC", "GCM"):
            package, _ = encrypt(b, "Sandi versi B", mode)
            with self.assertRaises(ValueError):
                decrypt(package, "Sandi versi B", digest(a))
            self.assertEqual(decrypt(package, "Sandi versi B", digest(b))[0], b)
            if mode == "CBC":
                with self.assertRaises(ValueError):
                    decrypt(package, "Sandi versi B")
            else:
                self.assertEqual(decrypt(package, "Sandi versi B")[0], b)

    def test_sandi_salah(self):
        for mode in ("CBC", "GCM"):
            package, _ = encrypt(b"latihan", "kunci latihan", mode)
            with self.assertRaises(ValueError):
                decrypt(package, "sandi keliru", digest(b"latihan"))

    def test_format(self):
        with self.assertRaises(ValueError):
            identify(b"bukan paket ini")


if __name__ == "__main__":
    unittest.main()
