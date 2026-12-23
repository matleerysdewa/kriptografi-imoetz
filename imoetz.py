"""Format .aes Imoetz. Kode header kompatibel dengan versi praktik sebelumnya."""
import os
from hashlib import sha256
from secrets import compare_digest
from time import perf_counter_ns

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

MAGIC = {"CBC": b"IMOETZ\x03", "GCM": b"IMOETZ\x01"}
DOCS = (".docx", ".pdf", ".txt")


def digest(data):
    return sha256(data).hexdigest()


def derive(password, salt):
    kdf = PBKDF2HMAC(hashes.SHA256(), 32, salt, 600_000)
    return kdf.derive(password.encode("utf-8"))


def encrypt(data, password, mode):
    """Hasil dan waktu AES dalam ms. Derivasi kunci di luar pengukuran."""
    salt = os.urandom(16)
    iv = os.urandom(16 if mode == "CBC" else 12)
    header = MAGIC[mode] + salt + iv
    key = derive(password, salt)

    start = perf_counter_ns()
    if mode == "CBC":
        pad = padding.PKCS7(128).padder()
        padded = pad.update(data) + pad.finalize()
        ctx = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
        body = ctx.update(padded) + ctx.finalize()
    else:
        # AESGCM menyertakan tag 16 byte. Header ikut diautentikasi.
        body = AESGCM(key).encrypt(iv, data, header)
    elapsed = (perf_counter_ns() - start) / 1e6
    return header + body, elapsed


def identify(data):
    for mode, marker in MAGIC.items():
        if data.startswith(marker):
            if mode == "GCM" and len(data) >= 51:
                return mode
            if mode == "CBC" and len(data) >= 55 and (len(data) - 39) % 16 == 0:
                return mode
    raise ValueError("Format .aes tidak dikenali atau file tidak lengkap.")


def decrypt(data, password, reference=""):
    """Kembalikan isi hanya jika semua pemeriksaan yang diminta lulus."""
    mode = identify(data)
    reference = reference.strip().lower()
    if mode == "CBC" and not reference:
        raise ValueError("CBC memerlukan SHA-256 dokumen asli dari sumber tepercaya.")
    if reference and (len(reference) != 64 or any(c not in "0123456789abcdef" for c in reference)):
        raise ValueError("SHA-256 harus terdiri dari 64 karakter heksadesimal.")

    key = derive(password, data[7:23])
    end = 39 if mode == "CBC" else 35
    header, iv, body = data[:end], data[23:end], data[end:]
    failure = "CBC tidak memiliki tag. Periksa sandi, file dan SHA-256 acuan."
    start = perf_counter_ns()
    if mode == "CBC":
        try:
            ctx = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
            padded = ctx.update(body) + ctx.finalize()
            unpad = padding.PKCS7(128).unpadder()
            plain = unpad.update(padded) + unpad.finalize()
        except ValueError:
            raise ValueError(failure) from None
    else:
        try:
            plain = AESGCM(key).decrypt(iv, body, header)
        except InvalidTag:
            raise ValueError("Tag GCM tidak valid. Periksa sandi dan file.") from None
        failure = "Tag GCM valid, tetapi SHA-256 berbeda dari acuan. Periksa versi dokumen."
    elapsed = (perf_counter_ns() - start) / 1e6

    # SHA-256 membandingkan isi dengan acuan luar dan bukan bagian dari AES.
    if reference and not compare_digest(digest(plain), reference):
        raise ValueError(failure)
    return plain, elapsed
