# Imoetz | Praktikum AES-256

Buka **Panduan.pdf** untuk praktik satu laptop dan satu HP. Kedua QR di halaman itu memuat teks SHA-256 dokumen contoh. Kode QR tetap sama untuk semua enkripsi dari dokumen asli yang sama. Jika kamu menyimpan ulang DOCX, gunakan hash yang dicetak oleh program.

## Siapkan laptop

Ekstrak ZIP ke folder baru yang dapat ditulis. Gunakan Python 3.10 atau lebih baru. Di Windows, klik dua kali **buka-menu-imoetz.cmd**. Peluncur membuat .venv jika belum ada, lalu memasang cryptography bila diperlukan. Instalasi pertama memerlukan internet. Di macOS atau Linux, jalankan dari folder hasil ekstraksi.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python menu-imoetz.py
```

## Percobaan di kelas

1. Pilih **1. CBC**. Tekan Enter pada pertanyaan file untuk menggunakan Jadwal A, atau tempel lokasi TXT, PDF atau DOCX. Buat frasa sandi panjang yang unik. Karakter sandi tidak terlihat saat diketik.
2. Ulangi dengan **2. GCM** untuk dokumen yang sama. Periksa folder keluaran. Setiap percobaan memiliki folder sendiri yang berisi .aes, SHA-256 asli, hasil.csv, dan perangkat.txt. Setiap enkripsi memakai salt dan IV atau nonce baru.
3. Untuk membuka hasil di laptop, pilih metode yang sama dan masukkan lokasi .aes. Masukkan sandi dan SHA-256 dokumen asli dari kanal tepercaya. SHA-256 wajib untuk CBC pada aplikasi ini, opsional untuk GCM. Saat tidak ada acuan GCM, aplikasi tetap memverifikasi tag. Tekan Enter pada pilihan metode untuk keluar.
4. Untuk memerankan orang yang hanya mendapat salinan, gunakan paket latihan sendiri dan satu sandi yang keliru. Catat pesan penolakan. Ulangi dengan sandi yang sesuai. Jangan menarik kesimpulan tentang penyebab penolakan hanya dari pesan tersebut.
5. Untuk contoh dokumen berbeda, gunakan dua jadwal sah di folder demo. Jadwal A menyebut pukul 09.00, B pukul 13.00. Periksa paket B dengan acuan A dan sandi benar. Tag GCM B valid, tetapi hash dokumen B berbeda dari acuan A. Lalu gunakan acuan B untuk membuka B. Uji ini membandingkan versi dokumen yang dibuat sebelum enkripsi.

Keempat paket di demo memakai sandi publik di **demo/Kartu-demo.txt**. Sandi ini hanya untuk latihan. Jika kamu mengenkripsi sendiri melalui menu, pakai sandi yang kamu buat. Jangan gunakan dokumen pribadi sebagai contoh.

## Pengiriman WhatsApp dan bagian 3.9

- Kirim hanya .aes melalui WhatsApp sebagai **Dokumen**. Berikan sandi dan hash acuan melalui kanal terpisah yang dipercaya. Jangan meminta penerima menjalankan lampiran HTML dari sumber yang belum diperiksa.
- Simpan hasil unduhan di HP. Coba buka .aes di pembaca dokumen biasa dan catat hasilnya. WhatsApp memindahkan berkas, sedangkan dekripsi format Imoetz memerlukan pembaca yang kompatibel.
- Untuk HP tanpa Python, pindahkan salinan **Imoetz.html** yang sudah diverifikasi ke HP lewat USB atau penyimpanan tepercaya. Buka dari pengelola berkas di browser modern, di luar pratinjau WhatsApp. Pilih .aes, isi sandi, dan masukkan acuan saat diperlukan. Tekan **Verifikasi dan buka**, lalu **Unduh dokumen**. File, sandi, dan hash diproses lokal. Sebagian HP memblokir skrip pada HTML lokal. Jika demikian, pembaca perlu diakses lewat HTTPS yang tepercaya atau gunakan Python di laptop. Tidak ada situs publik yang disertakan.
- Untuk memenuhi langkah Python pada bagian 3.9, salin hasil unduhan HP kembali ke folder baru di laptop. Dekripsi salinan itu melalui menu. Bandingkan hash dan buka dokumennya. Bedakan hasil Python dari uji tambahan di browser.
- Catat bukti enkripsi, pengiriman, unduhan, pembacaan langsung, dekripsi, dokumen pulih, dan SHA-256. Pengiriman WhatsApp serta kompatibilitas HP perlu diuji pada perangkat kalian.

## Data penelitian

Untuk membandingkan semua sampel, buka CMD di folder program setelah menjalankan peluncur dan jalankan `.venv\Scripts\python.exe benchmark.py`. Pada Linux gunakan `.venv/bin/python benchmark.py`. Enam sampel mencakup TXT, PDF dan DOCX dengan dua ukuran per format. Pasangan diukur pada file yang sama. CSV menyertakan tiga ulangan per mode dan rata-rata per file. Periksa baris **Rata-rata** untuk setiap pasangan dengan SHA-256 asli yang sama.

- **ciphertext_B** memuat panjang ciphertext murni termasuk padding CBC bila ada. **file_aes_B** memuat ukuran paket lengkap beserta metadata, sesuai parameter bagian 3.6. GCM mempunyai tag 16 byte. CBC tidak mempunyai tag.
- Pengukuran waktu AES meliputi padding CBC atau pemrosesan tag GCM. Derivasi kunci, pembuatan nilai acak, baca/tulis, SHA-256, dan WhatsApp berada di luar pengukuran. Seluruh file diproses di RAM. Durasi file kecil bisa berfluktuasi.
- **bukti-lokal** berisi contoh hasil dari satu lingkungan Linux. **demo/observasi-python.csv** mencatat dekripsi sampel A dan B. Jangan menganggap data tersebut hasil dari laptop atau HP kalian. Untuk bagian 3.8 ulangi benchmark pada dua laptop dengan sampel dan konfigurasi yang sama. Tambahkan model CPU secara manual bila perangkat.txt hanya menampilkan arsitektur.

## Apa yang dibuktikan

CBC memakai PKCS7 dan IV acak 16 byte. CBC sendiri tidak memastikan integritas. Padding yang benar tidak membuktikan bahwa isi cocok. Aplikasi hanya menyimpan hasil CBC jika SHA-256 cocok dengan acuan tepercaya dari pengirim. Jika sumber acuan tidak tepercaya, perbandingan ini tidak menjamin keaslian.

GCM memakai nonce acak 12 byte. Header turut diautentikasi. Jika ciphertext berubah dan tidak cocok dengan tag, verifikasi gagal dan aplikasi tidak mengeluarkan dokumen. Kegagalan juga dapat terjadi karena sandi salah atau kerusakan file. Tag tidak mengidentifikasi orang yang mengirim file, penyebab kesalahan, atau versi jadwal terbaru.

Kedua metode memakai PBKDF2-HMAC-SHA256 dengan 600.000 iterasi, salt acak 16 byte dan kunci AES 256 bit. Nama file terlihat dan berada di luar data terautentikasi. Versi ini tidak menyertakan uji manipulasi ciphertext. Gunakan GCM untuk pertukaran dokumen yang memerlukan autentikasi bawaan.

## Berkas program

- menu-imoetz.py menangani interaksi pengguna.
- imoetz.py memuat implementasi Python kedua metode untuk bagian 2.2 dan 2.3.
- benchmark.py mengukur putaran enkripsi dan dekripsi menggunakan implementasi yang sama.
- test_imoetz.py menguji pemulihan, sandi salah, pencocokan versi dan format. Jalankan `python -m unittest -v` di lingkungan aktif.
