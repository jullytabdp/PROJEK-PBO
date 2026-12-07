# Rancangan Sistem (Sinkronisasi Akhir)
**Sistem Informasi Manajemen Gudang dan Distribusi Hijab ke Toko**

Dokumen ini menyinkronkan tiga rancangan diagram (**Use Case Diagram**, **Entity Relationship Diagram**, dan **Class Diagram**) terhadap implementasi akhir kode program (mengikuti pola modul Praktikum PBO) dan basis data `db_gudang_hijab.sql`.

---

## 1. Use Case Diagram (Sinkron dengan Fitur Aplikasi)

```mermaid
flowchart LR
    Admin([Admin])
    Staf([Staf Gudang])

    subgraph Sistem["Sistem Gudang dan Distribusi Hijab"]
        UC_Login(["Login"])
        UC_Logout(["Logout"])
        UC_Cari(["Cari Produk"])

        UC_Produk(["Mengelola Data Produk"])
        UC_LihatProduk(["Lihat Produk"])
        UC_TambahProduk(["Tambah Produk"])
        UC_UbahProduk(["Ubah Produk"])
        UC_HapusProduk(["Hapus Produk"])

        UC_Toko(["Mengelola Data Toko"])
        UC_LihatToko(["Lihat Toko"])
        UC_TambahToko(["Tambah Toko"])
        UC_UbahToko(["Ubah Toko"])
        UC_HapusToko(["Hapus Toko"])

        UC_Kirim(["Mengelola Data Pengiriman"])
        UC_LihatKirim(["Lihat Pengiriman"])
        UC_TambahKirim(["Tambah Pengiriman"])
        UC_UbahKirim(["Ubah Pengiriman"])
        UC_HapusKirim(["Hapus Pengiriman"])
        UC_CekStok(["Cek Ketersediaan Stok"])
        UC_KurangiStok(["Kurangi Stok Produk"])
        UC_SesuaiStok(["Sesuaikan Stok Produk"])
        UC_KembaliStok(["Kembalikan Stok Produk"])

        UC_Pengguna(["Mengelola Data Pengguna"])
        UC_LihatUser(["Lihat Pengguna"])
        UC_TambahUser(["Tambah Pengguna"])
        UC_UbahUser(["Ubah Pengguna"])
        UC_HapusUser(["Hapus Pengguna"])
    end

    Admin --> UC_Login
    Admin --> UC_Logout
    Admin --> UC_Cari
    Admin --> UC_Produk
    Admin --> UC_Toko
    Admin --> UC_Kirim
    Admin --> UC_Pengguna

    Staf --> UC_Login
    Staf --> UC_Logout
    Staf --> UC_Cari
    Staf --> UC_LihatProduk
    Staf --> UC_LihatToko
    Staf --> UC_Kirim

    UC_Produk -.->|include| UC_LihatProduk
    UC_TambahProduk -.->|extend| UC_Produk
    UC_UbahProduk -.->|extend| UC_Produk
    UC_HapusProduk -.->|extend| UC_Produk

    UC_Toko -.->|include| UC_LihatToko
    UC_TambahToko -.->|extend| UC_Toko
    UC_UbahToko -.->|extend| UC_Toko
    UC_HapusToko -.->|extend| UC_Toko

    UC_Kirim -.->|include| UC_LihatKirim
    UC_TambahKirim -.->|extend| UC_Kirim
    UC_UbahKirim -.->|extend| UC_Kirim
    UC_HapusKirim -.->|extend| UC_Kirim

    UC_TambahKirim -.->|include| UC_CekStok
    UC_TambahKirim -.->|include| UC_KurangiStok
    UC_UbahKirim -.->|include| UC_SesuaiStok
    UC_HapusKirim -.->|include| UC_KembaliStok

    UC_Pengguna -.->|include| UC_LihatUser
    UC_TambahUser -.->|extend| UC_Pengguna
    UC_UbahUser -.->|extend| UC_Pengguna
    UC_HapusUser -.->|extend| UC_Pengguna
```

---

## 2. Entity Relationship Diagram (Sinkron dengan `db_gudang_hijab.sql`)

```mermaid
erDiagram
    PENGGUNA {
        int id_pengguna PK
        varchar nama_lengkap
        varchar username UK
        varchar password
        varchar role
    }

    TOKO {
        int id_toko PK
        varchar nama_toko
        varchar alamat
        varchar no_hp
    }

    PRODUK {
        int id_produk PK
        varchar nama_produk
        varchar jenis_produk
        varchar warna
        varchar bahan
        int stok
        int id_toko FK
    }

    PENGIRIMAN {
        int id_pengiriman PK
        int id_produk FK
        int id_toko FK
        date tanggal
        int jumlah
        varchar status
    }

    TOKO ||--o{ PRODUK : "id_toko opsional (nullable)"
    PRODUK ||--o{ PENGIRIMAN : "dikirim dalam (RESTRICT / CASCADE)"
    TOKO ||--o{ PENGIRIMAN : "menerima (RESTRICT / CASCADE)"
```

---

## 3. Class Diagram (Sinkron dengan Kode Program)

```mermaid
classDiagram
    class connectiondb {
        +DB_CONFIG: dict
        +mydb: MySQLConnection
        +get_connection() MySQLConnection
        +get_mydb() MySQLConnection
    }

    class Pengguna {
        -__id_pengguna: int
        -__nama_lengkap: str
        -__username: str
        -__password: str
        -__role: str
        +get_id_pengguna() int
        +get_nama_lengkap() str
        +set_nama_lengkap(nama)
        +get_username() str
        +set_username(username)
        +set_password(password)
        +get_role() str
        +set_role(role)
        +cek_password(pw) bool
        +is_admin() bool
        +login(username, password) tuple
        +select_data() list
        +insert_data() tuple
        +update_data(password_baru) tuple
        +delete_data(id_pengguna) tuple
    }

    class Produk {
        #_id_produk: int
        #_nama_produk: str
        #_stok: int
        +get_id_produk() int
        +set_id_produk(id_produk)
        +get_nama_produk() str
        +set_nama_produk(nama)
        +get_stok() int
        +set_stok(stok)
        +kurangi_stok(jumlah)
        +kembalikan_stok(jumlah)
        +info() str
    }

    class Hijab {
        -__jenis_produk: str
        -__warna: str
        -__bahan: str
        -__id_toko: int
        +get_jenis_produk() str
        +set_jenis_produk(jenis)
        +get_warna() str
        +set_warna(warna)
        +get_bahan() str
        +set_bahan(bahan)
        +get_id_toko() int
        +set_id_toko(id_toko)
        +info() str
        +select_all() list
        +cari(keyword) list
        +select_by_id(id_produk) Hijab
        +insert_data() tuple
        +update_data() tuple
        +delete_data(id_produk) tuple
    }

    class Toko {
        -__id_toko: int
        -__nama_toko: str
        -__alamat: str
        -__no_hp: str
        +get_id_toko() int
        +set_id_toko(id_toko)
        +get_nama_toko() str
        +set_nama_toko(nama)
        +get_alamat() str
        +set_alamat(alamat)
        +get_no_hp() str
        +set_no_hp(no_hp)
        +select_data() list
        +select_by_id(id_toko) Toko
        +insert_data() tuple
        +update_data() tuple
        +delete_data(id_toko) tuple
    }

    class Pengiriman {
        -__id_pengiriman: int
        -__id_produk: int
        -__id_toko: int
        -__tanggal: str
        -__jumlah: int
        -__status: str
        -__produk: Hijab
        -__toko: Toko
        +get_id_pengiriman() int
        +get_id_produk() int
        +get_id_toko() int
        +get_tanggal() str
        +get_jumlah() int
        +get_status() str
        +cek_ketersediaan_stok(stok_tersedia) bool
        +select_relasi() list
        +insert_data() tuple
        +update_data() tuple
        +ubah_status(id_pengiriman, status) tuple
        +delete_data(id_pengiriman) tuple
    }

    class HalamanLogin
    class AppController {
        +show_login()
        +proses_login()
        +logout()
        +run()
    }
    class HalamanAdmin
    class HalamanStaf
    class Dialog_tambah_produk
    class Dialog_ubah_produk
    class Dialog_tambah_toko
    class Dialog_ubah_toko
    class Dialog_tambah_pengiriman
    class Dialog_ubah_pengiriman
    class Dialog_tambah_pengguna
    class Dialog_ubah_pengguna

    Produk <|-- Hijab : Inheritance
    Hijab "1" -- "0..*" Pengiriman : dikirim dalam
    Toko "1" -- "0..*" Pengiriman : menerima
    Pengguna ..> connectiondb : menggunakan
    Hijab ..> connectiondb : menggunakan
    Toko ..> connectiondb : menggunakan
    Pengiriman ..> connectiondb : menggunakan
    AppController --> HalamanLogin
    AppController --> Pengguna
    AppController --> HalamanAdmin
    AppController --> HalamanStaf
    HalamanAdmin --> Hijab
    HalamanAdmin --> Toko
    HalamanAdmin --> Pengiriman
    HalamanAdmin --> Pengguna
    HalamanAdmin --> Dialog_tambah_produk
    HalamanAdmin --> Dialog_ubah_produk
    HalamanAdmin --> Dialog_tambah_toko
    HalamanAdmin --> Dialog_ubah_toko
    HalamanAdmin --> Dialog_tambah_pengiriman
    HalamanAdmin --> Dialog_ubah_pengiriman
    HalamanAdmin --> Dialog_tambah_pengguna
    HalamanAdmin --> Dialog_ubah_pengguna
    HalamanStaf --> Hijab
    HalamanStaf --> Toko
    HalamanStaf --> Pengiriman
    HalamanStaf --> Dialog_tambah_pengiriman
    HalamanStaf --> Dialog_ubah_pengiriman
```
