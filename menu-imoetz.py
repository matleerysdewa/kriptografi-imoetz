"""Pilih metode, lalu tunjuk dokumen asli untuk enkripsi atau .aes untuk dekripsi."""
from getpass import getpass
from pathlib import Path

from benchmark import new_folder, run
from imoetz import decrypt, digest, identify, DOCS

ROOT = Path(__file__).resolve().parent


def receive(path, mode):
    data = path.read_bytes()
    actual = identify(data)
    if mode != actual:
        raise ValueError(f"File ini menggunakan {actual}. Pilih {actual}.")
    password = getpass("Sandi pengirim > ")
    if mode == "CBC":
        print("CBC tidak memiliki tag. Pakai hash asli dari kanal tepercaya.")
        ref = input("SHA-256 asli > ")
    else:
        ref = input("SHA-256 asli (Enter untuk cek tag saja) > ")
    plain, ms = decrypt(data, password, ref)
    name = path.stem.removesuffix("." + mode.lower())
    if Path(name).suffix.lower() not in DOCS:
        name = "dokumen.pulih"
    out = new_folder(ROOT, "pulih") / name
    with out.open("xb") as stream:
        stream.write(plain)
    if mode == "GCM":
        print("Tag GCM valid.")
    if ref.strip():
        print("Isi cocok dengan SHA-256 acuan.")
    print(f"Dekripsi {ms:.4f} ms | {len(plain)} B")
    print("SHA-256 pulih", digest(plain))
    print("Tersimpan di", out)


def main():
    print("\n1. CBC\n2. GCM")
    choice = input("Pilih (Enter untuk keluar) > ").strip()
    if not choice:
        return False
    mode = {"1": "CBC", "2": "GCM"}.get(choice)
    if not mode:
        raise ValueError("Pilih 1 atau 2.")
    name = input("File asli atau .aes (Enter untuk Jadwal-A.docx) > ").strip().strip('"')
    path = Path(name).expanduser() if name else ROOT / "demo/Jadwal-A.docx"
    if not path.is_file():
        raise ValueError("File tidak ditemukan. Periksa lokasi file.")
    if path.suffix.lower() in (".aes", ".imo", ".gcm"):
        receive(path, mode)
    elif path.suffix.lower() in DOCS:
        password = getpass("Sandi baru (minimal 12 karakter) > ")
        if len(password) < 12 or password != getpass("Ulangi sandi > "):
            raise ValueError("Sandi terlalu pendek atau berbeda.")
        run([path], new_folder(ROOT, mode), [mode], password)
        print("Berikan sandi dan SHA-256 asli lewat kanal tepercaya yang terpisah.")
    else:
        raise ValueError("Gunakan TXT, PDF, DOCX atau .aes.")
    return True


if __name__ == "__main__":
    while True:
        try:
            if not main():
                break
        except (ValueError, OSError) as error:
            print("Gagal.", error)
        except (EOFError, KeyboardInterrupt):
            break
