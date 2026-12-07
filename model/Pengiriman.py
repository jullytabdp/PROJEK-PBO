"""Modul model Pengiriman yang berelasi dengan Produk (Hijab) dan Toko."""

from mysql.connector import Error
from model.connectiondb import get_connection
from model.Produk import Hijab
from model.Toko import Toko


class Pengiriman:
    """Merepresentasikan transaksi distribusi hijab dari gudang ke toko."""

    STATUS_VALID = ("Diproses", "Dikirim", "Selesai")

    def __init__(
        self,
        id_pengiriman=None,
        id_produk=None,
        id_toko=None,
        tanggal="",
        jumlah=0,
        status="Diproses",
        produk=None,
        toko=None,
    ):
        self.__id_pengiriman = id_pengiriman
        self.__id_produk = id_produk
        self.__id_toko = id_toko
        self.__tanggal = str(tanggal)
        self.__jumlah = int(jumlah)
        self.__status = status
        self.__produk = produk
        self.__toko = toko

    def get_id_pengiriman(self):
        return self.__id_pengiriman

    def set_id_pengiriman(self, id_pengiriman):
        self.__id_pengiriman = id_pengiriman

    def get_id_produk(self):
        return self.__id_produk

    def set_id_produk(self, id_produk):
        self.__id_produk = id_produk

    def get_id_toko(self):
        return self.__id_toko

    def set_id_toko(self, id_toko):
        self.__id_toko = id_toko

    def get_tanggal(self):
        return self.__tanggal

    def set_tanggal(self, tanggal):
        self.__tanggal = str(tanggal)

    def get_jumlah(self):
        return self.__jumlah

    def set_jumlah(self, jumlah):
        nilai = int(jumlah)
        if nilai <= 0:
            raise ValueError("Jumlah pengiriman harus lebih dari 0.")
        self.__jumlah = nilai

    def get_status(self):
        return self.__status

    def set_status(self, status):
        if status not in self.STATUS_VALID:
            raise ValueError("Status pengiriman tidak valid.")
        self.__status = status

    def get_produk(self):
        return self.__produk

    def set_produk(self, produk):
        self.__produk = produk

    def get_toko(self):
        return self.__toko

    def set_toko(self, toko):
        self.__toko = toko

    def cek_ketersediaan_stok(self, stok_tersedia):
        """Memeriksa apakah stok mencukupi untuk jumlah pengiriman ini."""
        return 0 < self.__jumlah <= int(stok_tersedia)

    @staticmethod
    def _bangun_hijab_terkunci(cursor, id_produk):
        cursor.execute(
            "SELECT id_produk, nama_produk, jenis_produk, warna, bahan, stok, id_toko "
            "FROM produk WHERE id_produk = %s FOR UPDATE",
            (id_produk,),
        )
        row = cursor.fetchone()
        return Hijab._dari_baris(row) if row else None

    @staticmethod
    def select_relasi():
        """Mengambil daftar pengiriman lengkap dengan nama produk dan nama toko."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            sql = (
                "SELECT pg.id_pengiriman, pg.id_produk, pr.nama_produk, "
                "pg.id_toko, tk.nama_toko, pg.tanggal, pg.jumlah, pg.status "
                "FROM pengiriman pg "
                "INNER JOIN produk pr ON pg.id_produk = pr.id_produk "
                "INNER JOIN toko tk ON pg.id_toko = tk.id_toko "
                "ORDER BY pg.id_pengiriman DESC"
            )
            cursor.execute(sql)
            return cursor.fetchall()
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def insert_data(self):
        """Menyimpan pengiriman baru dan mengurangi stok produk secara transaksional."""
        if self.__jumlah <= 0:
            return False, "Jumlah pengiriman harus lebih dari 0."

        # Relasi ke kelas Toko: pastikan toko tujuan ada dan simpan objeknya.
        toko = Toko.select_by_id(self.__id_toko)
        if toko is None:
            return False, "Toko tujuan tidak ditemukan."
        self.__toko = toko

        conn = None
        cursor = None
        try:
            conn = get_connection()
            conn.start_transaction()
            cursor = conn.cursor(dictionary=True)

            hijab = self._bangun_hijab_terkunci(cursor, self.__id_produk)
            if not hijab:
                conn.rollback()
                return False, "Produk hijab tidak ditemukan."

            if not self.cek_ketersediaan_stok(hijab.get_stok()):
                conn.rollback()
                return (
                    False,
                    f"Stok '{hijab.get_nama_produk()}' tidak mencukupi "
                    f"(tersedia: {hijab.get_stok()}, diminta: {self.__jumlah}).",
                )

            hijab.kurangi_stok(self.__jumlah)
            self.__produk = hijab

            cursor.execute(
                "INSERT INTO pengiriman (id_produk, id_toko, tanggal, jumlah, status) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    self.__id_produk,
                    self.__id_toko,
                    self.__tanggal,
                    self.__jumlah,
                    self.__status,
                ),
            )
            self.__id_pengiriman = cursor.lastrowid

            cursor.execute(
                "UPDATE produk SET stok = %s WHERE id_produk = %s",
                (hijab.get_stok(), hijab.get_id_produk()),
            )
            conn.commit()
            return (
                True,
                f"Pengiriman {hijab.get_nama_produk()} ke {toko.get_nama_toko()} "
                "berhasil ditambahkan dan stok gudang telah diperbarui.",
            )
        except (Error, ValueError) as err:
            if conn:
                conn.rollback()
            return False, f"Gagal menyimpan pengiriman: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def update_data(self):
        """Memperbarui data pengiriman dan menyesuaikan stok produk secara aman."""
        if self.__jumlah <= 0:
            return False, "Jumlah pengiriman harus lebih dari 0."

        toko = Toko.select_by_id(self.__id_toko)
        if toko is None:
            return False, "Toko tujuan tidak ditemukan."
        self.__toko = toko

        conn = None
        cursor = None
        try:
            conn = get_connection()
            conn.start_transaction()
            cursor = conn.cursor(dictionary=True)

            cursor.execute(
                "SELECT id_produk, jumlah FROM pengiriman WHERE id_pengiriman = %s FOR UPDATE",
                (self.__id_pengiriman,),
            )
            lama = cursor.fetchone()
            if not lama:
                conn.rollback()
                return False, "Data pengiriman tidak ditemukan."

            id_produk_lama = lama["id_produk"]
            jumlah_lama = int(lama["jumlah"])

            if id_produk_lama == self.__id_produk:
                hijab = self._bangun_hijab_terkunci(cursor, self.__id_produk)
                if not hijab:
                    conn.rollback()
                    return False, "Produk hijab tidak ditemukan."
                hijab.kembalikan_stok(jumlah_lama)
                hijab.kurangi_stok(self.__jumlah)
                cursor.execute(
                    "UPDATE produk SET stok = %s WHERE id_produk = %s",
                    (hijab.get_stok(), hijab.get_id_produk()),
                )
            else:
                hijab_lama = self._bangun_hijab_terkunci(cursor, id_produk_lama)
                if hijab_lama:
                    hijab_lama.kembalikan_stok(jumlah_lama)
                    cursor.execute(
                        "UPDATE produk SET stok = %s WHERE id_produk = %s",
                        (hijab_lama.get_stok(), hijab_lama.get_id_produk()),
                    )

                hijab_baru = self._bangun_hijab_terkunci(cursor, self.__id_produk)
                if not hijab_baru:
                    conn.rollback()
                    return False, "Produk tujuan baru tidak ditemukan."
                hijab_baru.kurangi_stok(self.__jumlah)
                cursor.execute(
                    "UPDATE produk SET stok = %s WHERE id_produk = %s",
                    (hijab_baru.get_stok(), hijab_baru.get_id_produk()),
                )

            cursor.execute(
                "UPDATE pengiriman SET id_produk = %s, id_toko = %s, "
                "tanggal = %s, jumlah = %s, status = %s WHERE id_pengiriman = %s",
                (
                    self.__id_produk,
                    self.__id_toko,
                    self.__tanggal,
                    self.__jumlah,
                    self.__status,
                    self.__id_pengiriman,
                ),
            )
            conn.commit()
            return True, "Data pengiriman dan penyesuaian stok berhasil diperbarui."
        except (Error, ValueError) as err:
            if conn:
                conn.rollback()
            return False, f"Gagal memperbarui pengiriman: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def ubah_status(id_pengiriman, status_baru):
        """Memperbarui hanya status pengiriman."""
        if status_baru not in Pengiriman.STATUS_VALID:
            return False, "Status pengiriman tidak valid."

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE pengiriman SET status = %s WHERE id_pengiriman = %s",
                (status_baru, id_pengiriman),
            )
            conn.commit()
            return True, "Status pengiriman berhasil diperbarui."
        except Error as err:
            return False, f"Gagal memperbarui status: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def delete_data(id_pengiriman):
        """Menghapus data pengiriman dan mengembalikan stok produk terkait."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            conn.start_transaction()
            cursor = conn.cursor(dictionary=True)

            cursor.execute(
                "SELECT id_produk, jumlah FROM pengiriman WHERE id_pengiriman = %s FOR UPDATE",
                (id_pengiriman,),
            )
            row = cursor.fetchone()
            if not row:
                conn.rollback()
                return False, "Data pengiriman tidak ditemukan."

            hijab = Pengiriman._bangun_hijab_terkunci(cursor, row["id_produk"])
            if hijab:
                hijab.kembalikan_stok(row["jumlah"])
                cursor.execute(
                    "UPDATE produk SET stok = %s WHERE id_produk = %s",
                    (hijab.get_stok(), hijab.get_id_produk()),
                )

            cursor.execute(
                "DELETE FROM pengiriman WHERE id_pengiriman = %s", (id_pengiriman,)
            )
            conn.commit()
            return True, "Data pengiriman berhasil dihapus dan stok produk telah dikembalikan."
        except (Error, ValueError) as err:
            if conn:
                conn.rollback()
            return False, f"Gagal menghapus pengiriman: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
