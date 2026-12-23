"""Pengukuran lokal pada data utuh. Waktu tidak mencakup derivasi kunci."""
import csv
import os
import platform
import sys
from statistics import mean
from pathlib import Path
from tempfile import mkdtemp

import cryptography
from imoetz import encrypt, decrypt, digest, DOCS


def ram():
    try:
        if sys.platform == "win32":
            import ctypes
            total = ctypes.c_ulonglong()
            if ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(total)):
                return f"{total.value / 1024**2:.1f} GiB"
        else:
            size = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
            return f"{size / 1024**3:.1f} GiB"
    except (AttributeError, OSError, ValueError):
        pass
    return "catat manual"


def new_folder(root, label):
    base = root / "keluaran"
    base.mkdir(exist_ok=True)
    return Path(mkdtemp(dir=base, prefix=label + "-"))


def measure(path, password, mode, writer):
    original = path.read_bytes()
    sha = digest(original)
    tag = 16 if mode == "GCM" else 0
    times = []
    for num in range(1, 4):
        package, enc = encrypt(original, password, mode)
        plain, dec = decrypt(package, password, sha)
        recovered = digest(plain)
        if recovered != sha:
            raise ValueError("Perbandingan isi gagal.")
        times.append((enc, dec))
        body_size = len(package) - (51 if tag else 39)
        name = path.name
        if name.lstrip().startswith(("=", "+", "-", "@")):
            name = "'" + name
        row = [name, path.suffix[1:].upper(), mode, num, enc, dec, len(original),
               body_size, tag, len(package), sha, recovered, "Sama"]
        writer.writerow(row)
    row[3:6] = ["Rata-rata", *map(mean, zip(*times))]
    writer.writerow(row)
    print(f"{mode} | {path.name} | {len(original)} B menjadi {len(package)} B")
    print(f"  Rata-rata 3 uji   Enkripsi {row[4]:.4f} ms   Dekripsi {row[5]:.4f} ms")
    print(f"  Ciphertext {body_size} B   Tag {tag} B   SHA-256 sama")
    return package, sha


def run(files, folder, modes, password=None):
    """Satu dokumen menghasilkan paket dari ulangan terakhir. Folder hanya diukur."""
    if password is not None and (len(files) != 1 or len(modes) != 1):
        raise ValueError("Pilih satu file dan satu metode untuk pengiriman.")
    with (folder / "perangkat.txt").open("x", encoding="utf8") as out:
        print(platform.platform(), platform.processor() or platform.machine(),
              f"CPU logis {os.cpu_count()}", f"RAM {ram()}", f"Python {sys.version}",
              f"cryptography {cryptography.__version__}", sep="\n", file=out)
    for mode in modes:
        test, _ = encrypt(b"pemanasan", "latihan", mode)
        decrypt(test, "latihan", digest(b"pemanasan"))
    with (folder / "hasil.csv").open("x", newline="", encoding="utf-8-sig") as out:
        writer = csv.writer(out)
        writer.writerow(["file", "format", "mode", "ulangan", "enkripsi_ms",
                         "dekripsi_ms", "asli_B", "ciphertext_B", "tag_B",
                         "file_aes_B", "SHA256_asli", "SHA256_pulih", "isi"])
        for i, path in enumerate(files):
            for mode in modes[::(-1 if i % 2 else 1)]:
                packed, sha = measure(path, password or os.urandom(32).hex(), mode, writer)
                if password is not None:
                    target = folder / (path.name + "." + mode.lower() + ".aes")
                    target.write_bytes(packed)
                    (folder / "SHA256-asli.txt").write_text(sha + "\n", encoding="utf8")
                    print("  SHA-256 asli", sha)
                    print("  Kirim sebagai dokumen WhatsApp", target)
    print("Hasil uji disimpan di", folder)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    files = sorted(p for p in (root / "sampel").glob("contoh-*") if p.suffix.lower() in DOCS)
    if not files:
        sys.exit("Folder sampel kosong.")
    run(files, new_folder(root, "pengukuran"), ["CBC", "GCM"])
