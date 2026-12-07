# Sistem Informasi Manajemen Gudang dan Distribusi Hijab ke Toko

Aplikasi desktop GUI berbasis **Python**, **PyQt5 (Qt Designer + `pyuic5`)**, dan **MySQL (`db_gudang_hijab`)** untuk UAS Praktikum Pemrograman Berbasis Objek (PBO), disusun mengikuti struktur modul praktikum.

## Struktur Folder Project

- `Main.py` — Entry point aplikasi (`HalamanLogin` & `AppController`).
- `requirements.txt` — Daftar paket Python (`PyQt5`, `mysql-connector-python`).
- `database/db_gudang_hijab.sql` — File SQL dump untuk membuat database `db_gudang_hijab`.
- `ui/` — Desain antarmuka Qt Designer (`.ui`) beserta hasil kompilasi `pyuic5` (`.py`):
  - `form_login.ui` / `form_login.py`
  - `dashboard_admin.ui` / `dashboard_admin.py`
  - `dashboard_staf.ui` / `dashboard_staf.py`
  - `tambah_produk.ui` / `.py`, `ubah_produk.ui` / `.py`
  - `tambah_toko.ui` / `.py`, `ubah_toko.ui` / `.py`
  - `tambah_pengiriman.ui` / `.py`, `ubah_pengiriman.ui` / `.py`
  - `tambah_pengguna.ui` / `.py`, `ubah_pengguna.ui` / `.py`
- `model/` — Koneksi MySQL (`connectiondb.py`) dan kelas domain OOP (`Pengguna.py`, `Produk.py`, `Toko.py`, `Pengiriman.py`).
- `controller/` — Logika dashboard dan dialog (`dashboard_admin.py`, `dashboard_staf.py`, `dialog_produk.py`, `dialog_toko.py`, `dialog_pengiriman.py`, `dialog_pengguna.py`).
- `docs/rancangan_sistem.md` — Dokumentasi Use Case Diagram, ERD, dan Class Diagram yang sinkron dengan kode.

## Cara Menjalankan

1. **Import Database MySQL**
   - Jalankan MySQL Server (XAMPP / Laragon / MySQL Workbench).
   - Import file `database/db_gudang_hijab.sql` melalui phpMyAdmin atau MySQL CLI.

2. **Install Dependensi**
   ```bash
   pip install -r requirements.txt
   ```

3. **Konfigurasi Koneksi (Opsional)**
   - Default koneksi di `model/connectiondb.py`: `host="localhost"`, `port=3306`, `user="root"`, `password=""`, `database="db_gudang_hijab"`, `use_pure=True`.

4. **Jalankan Aplikasi**
   ```bash
   python Main.py
   ```

## Akun Bawaan Database

| Username | Password | Role | Hak Akses |
| :--- | :--- | :--- | :--- |
| `admin` | `admin123` | `Admin` | Kelola Produk, Toko, Pengiriman, dan Pengguna |
| `staf` | `staf123` | `StafGudang` | Lihat/Cari Produk, Lihat Toko, Kelola Pengiriman |
