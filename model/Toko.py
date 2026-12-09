"""Modul model Toko untuk manajemen toko tujuan distribusi."""

import re

from mysql.connector import Error
from model.connectiondb import get_connection


class Toko:
    """Merepresentasikan entitas toko penerima distribusi hijab."""

    def __init__(self, id_toko=None, nama_toko="", alamat="", no_hp="", validasi=True):
        """Membuat objek Toko.

        validasi=True  : isian lewat setter, jadi nilai yang salah ditolak (ValueError).
        validasi=False : dipakai hanya saat membaca baris dari database yang sudah tersimpan.
        """
        self.__id_toko = id_toko
        self.__nama_toko = ""
        self.__alamat = ""
        self.__no_hp = ""
        if validasi:
            self.set_nama_toko(nama_toko)
            self.set_alamat(alamat)
            self.set_no_hp(no_hp)
        else:
            self.__nama_toko = (nama_toko or "").strip()
            self.__alamat = (alamat or "").strip()
            self.__no_hp = (no_hp or "").strip()

    def get_id_toko(self):
        return self.__id_toko

    def set_id_toko(self, id_toko):
        self.__id_toko = id_toko

    def get_nama_toko(self):
        return self.__nama_toko

    def set_nama_toko(self, nama_toko):
        if not nama_toko or not nama_toko.strip():
            raise ValueError("Nama toko tidak boleh kosong.")
        self.__nama_toko = nama_toko.strip()

    def get_alamat(self):
        return self.__alamat

    def set_alamat(self, alamat):
        if not alamat or not alamat.strip():
            raise ValueError("Alamat toko tidak boleh kosong.")
        self.__alamat = alamat.strip()

    def get_no_hp(self):
        return self.__no_hp

    def set_no_hp(self, no_hp):
        if not no_hp or not no_hp.strip():
            raise ValueError("No. HP toko tidak boleh kosong.")
        bersih = re.sub(r"[\s-]", "", no_hp)
        if not re.fullmatch(r"\+?\d{8,15}", bersih):
            raise ValueError("No. HP harus berupa angka (8-15 digit).")
        self.__no_hp = bersih

    @staticmethod
    def _ke_teks(nilai):
        if nilai is None:
            return ""
        if isinstance(nilai, (bytes, bytearray)):
            return nilai.decode("utf-8", errors="replace")
        return str(nilai)

    @classmethod
    def _dari_baris(cls, row):
        return cls(
            id_toko=row["id_toko"],
            nama_toko=cls._ke_teks(row["nama_toko"]),
            alamat=cls._ke_teks(row["alamat"]),
            no_hp=cls._ke_teks(row["no_hp"]),
            validasi=False,
        )


#   ---------------- CRUD MASTER DATA TOKO ------------------------------


    @staticmethod
    def select_data():
        """Mengambil seluruh data toko dari database."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id_toko, nama_toko, alamat, no_hp FROM toko ORDER BY id_toko ASC"
            )
            return [Toko._dari_baris(row) for row in cursor.fetchall()]
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def select_by_id(id_toko):
        """Mengambil satu data toko berdasarkan id_toko."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id_toko, nama_toko, alamat, no_hp FROM toko WHERE id_toko = %s LIMIT 1",
                (id_toko,),
            )
            row = cursor.fetchone()
            return Toko._dari_baris(row) if row else None
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def insert_data(self):
        """Menyimpan data toko baru ke database."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO toko (nama_toko, alamat, no_hp) VALUES (%s, %s, %s)",
                (self.__nama_toko, self.__alamat, self.__no_hp),
            )
            conn.commit()
            self.__id_toko = cursor.lastrowid
            return True, "Data toko berhasil ditambahkan."
        except Error as err:
            return False, f"Gagal menyimpan data toko: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def update_data(self):
        """Memperbarui data toko pada database."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE toko SET nama_toko = %s, alamat = %s, no_hp = %s WHERE id_toko = %s",
                (self.__nama_toko, self.__alamat, self.__no_hp, self.__id_toko),
            )
            conn.commit()
            return True, "Data toko berhasil diperbarui."
        except Error as err:
            return False, f"Gagal memperbarui data toko: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def delete_data(id_toko):
        """Menghapus data toko dengan penanganan relasi foreign key."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM toko WHERE id_toko = %s", (id_toko,))
            conn.commit()
            if cursor.rowcount == 0:
                return False, "Data toko tidak ditemukan."
            return True, "Data toko berhasil dihapus."
        except Error as err:
            if err.errno == 1451:
                return (
                    False,
                    "Toko tidak dapat dihapus karena masih memiliki riwayat pengiriman.",
                )
            return False, f"Gagal menghapus data toko: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
