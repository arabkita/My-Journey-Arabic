# Arsip Belajar Bahasa Arab

Situs statis (HTML, CSS, JS biasa) tanpa dependensi, tanpa database, tanpa login. Tidak ada `npm install`, jadi tidak ada rantai pasokan paket yang bisa disusupi.

## Struktur
- `index.html` dan halaman lain: isi materi (edit langsung dengan teks editor)
- `js/data.js`: data kosakata dan soal kuis
- `css/style.css`: tampilan
- `_headers`: header keamanan (Cloudflare Pages / Netlify)
- `tools/cek_keamanan.py`: pemindai sebelum publikasi

## Cara termudah (tanpa Python, tanpa zip): lewat browser GitHub
Setelah situs ada di GitHub, folder berikut cukup diisi lewat tombol **Add file > Upload files** (atau ikon pensil untuk mengedit file):
- `catatan/` : file .txt catatan
- `pdf/` : file .pdf
- `data/kosakata.txt` : satu kata per baris, `arab = arti = kategori`
- `data/kuis.txt` : satu soal per blok (lihat contoh di dalam file)

Setiap kali ada perubahan di folder-folder itu, GitHub Actions (`.github/workflows/bangun.yml`) otomatis membangun halaman, menjalankan pemeriksa keamanan, lalu menyimpan hasilnya. Bila pemeriksa gagal, hasil tidak disimpan. Tunggu 1-3 menit, lalu segarkan situs. Status bisa dilihat di tab **Actions**.

## Tema untuk semua fitur
- **Kosakata:** kolom ketiga di `data/kosakata.txt` (`arab = arti = tema`).
- **Kuis:** baris `@ Nama Tema` di dalam soal, atau blok berisi satu baris `@ Nama Tema` sebagai tema bawaan soal sesudahnya.
- **Catatan dan PDF:** nama **subfolder** = tema, misalnya `catatan/Nahwu/bab-1.txt` dan `pdf/Sharaf/tashrif.pdf`.
- Halaman **Tema** merangkum semuanya per tema. Garis bawah/tanda hubung pada nama folder tampil sebagai spasi.

## Cara lokal (opsional, butuh Python)
1. Catatan: buat file `.txt` di folder `catatan/` (UTF-8). Baris pertama = judul. Format:
   `## Judul bagian`, `### Sub judul`, `- poin`, `> kotak penting`, `**tebal**`.
   Baris Arab dikenali otomatis dan ditampilkan kanan-ke-kiri.
2. PDF: taruh di folder `pdf/` (nama file huruf/angka/tanda hubung, tanpa simbol aneh).
3. Jalankan `python3 -I tools/bangun.py`, lalu `python3 -I tools/cek_keamanan.py`.
   Halaman Catatan dan Perpustakaan (lengkap dengan checksum SHA-256) dibuat otomatis,
   dan menu di semua halaman ikut diperbarui.
4. Unggah ulang semua ke GitHub.

## Cara menambah konten (manual)
1. Salin satu halaman (mis. `nahwu.html`) jadi halaman baru, ubah judul dan isinya.
2. Tambahkan tautan di menu `<nav>` pada semua halaman.
3. Kosakata/kuis: tambah baris di `js/data.js` meniru format yang ada.
4. Teks Arab: tulis dalam elemen `class="ar"` agar tampil kanan-ke-kiri.

## Cara menerbitkan (GitHub Pages)
1. Buat repositori publik di GitHub, unggah semua isi folder ini.
2. Settings > Pages > Deploy from branch > `main` / root.
3. Opsional: pakai Cloudflare Pages agar `_headers` aktif (CSP lengkap, HSTS, anti-iframe).

## Pengamanan akun (ini sumber peretasan paling umum)
- Aktifkan **2FA (aplikasi autentikator atau passkey)** di GitHub, Cloudflare, dan email pendaftar.
- Pakai kata sandi unik dari pengelola kata sandi. Email pemulihan juga harus ber-2FA.
- Aktifkan branch protection pada `main`; jangan beri akses tulis ke orang yang tidak dikenal.
- Jangan simpan token/kunci di repositori. Tidak ada yang perlu dirahasiakan di situs ini.
- Jika memakai domain sendiri: aktifkan kunci registrar (registrar lock) dan DNSSEC bila tersedia, serta perpanjang otomatis.
- Daftarkan juga variasi nama domain yang mirip bila memungkinkan, untuk mempersulit tiruan.

## Aturan agar situs tetap aman
- Jangan menambah skrip, font, atau gambar dari domain luar. CSP akan memblokirnya.
- Jangan menambah formulir, komentar, atau widget donasi. Lebih baik tautkan ke platform resmi.
- Setiap PDF yang diunggah: tulis checksum SHA-256 di `keamanan.html`. Hanya unggah berkas yang Anda buat atau sudah Anda periksa.
- Sebelum setiap publikasi jalankan: `python3 -I tools/cek_keamanan.py`
- Cek tautan luar secara berkala; tautan yang domainnya berpindah tangan bisa berubah jadi situs jahat.

## Lisensi
Kode: MIT (lihat `LICENSE`). Untuk isi catatan Anda, pilih lisensi sendiri, misalnya CC BY-SA 4.0, lalu tulis di footer.
Hormati hak cipta kitab dan buku; tautkan ke sumbernya, jangan unggah ulang karya berhak cipta.
