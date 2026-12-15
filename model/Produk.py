from mysql.connector import Error
from model.connectiondb import get_connection


class Produk:
    """Superclass yang merepresentasikan produk umum di gudang."""

    def __init__(self, id_produk=None, nama_produk="", stok=0, id_toko=None):
        self._id_produk = id_produk
        self._nama_produk = nama_produk.strip()
        self._stok = int(stok)
        self._id_toko = id_toko

    def get_id_produk(self):
        return self._id_produk

    def set_id_produk(self, id_produk):
        self._id_produk = id_produk

    def get_nama_produk(self):
        return self._nama_produk

    def set_nama_produk(self, nama_produk):
        if not nama_produk or not nama_produk.strip():
            raise ValueError("Nama produk tidak boleh kosong.")
        self._nama_produk = nama_produk.strip()

    def get_stok(self):
        return self._stok

    def set_stok(self, stok):
        nilai_stok = int(stok)
        if nilai_stok < 0:
            raise ValueError("Stok produk tidak boleh bernilai negatif.")
        self._stok = nilai_stok

    def get_id_toko(self):
        return self._id_toko

    def set_id_toko(self, id_toko):
        self._id_toko = id_toko

    def kurangi_stok(self, jumlah):
        """Mengurangi stok produk jika jumlah valid dan stok mencukupi."""
        jumlah = int(jumlah)
        if jumlah <= 0:
            raise ValueError("Jumlah pengurangan stok harus lebih dari 0.")
        if jumlah > self._stok:
            raise ValueError(
                f"Stok '{self._nama_produk}' tidak mencukupi "
                f"(tersedia: {self._stok}, diminta: {jumlah})."
            )
        self._stok -= jumlah

    def kembalikan_stok(self, jumlah):
        """Menambahkan kembali stok produk."""
        jumlah = int(jumlah)
        if jumlah <= 0:
            raise ValueError("Jumlah pengembalian stok harus lebih dari 0.")
        self._stok += jumlah

    def info(self):
        """Mengembalikan ringkasan informasi produk."""
        return f"{self._nama_produk} (Stok: {self._stok})"


class Hijab(Produk):
    """Subclass dari Produk yang menambahkan atribut khusus hijab dan akses database."""

    def __init__(
        self,
        id_produk=None,
        nama_produk="",
        jenis_produk="",
        warna="",
        bahan="",
        stok=0,
        id_toko=None,
    ):
        super().__init__(
            id_produk=id_produk,
            nama_produk=nama_produk,
            stok=stok,
            id_toko=id_toko
        )
        self.__jenis_produk = jenis_produk.strip()
        self.__warna = warna.strip()
        self.__bahan = bahan.strip()

    def get_jenis_produk(self):
        return self.__jenis_produk

    def set_jenis_produk(self, jenis_produk):
        if not jenis_produk or not jenis_produk.strip():
            raise ValueError("Jenis produk tidak boleh kosong.")
        self.__jenis_produk = jenis_produk.strip()

    def get_warna(self):
        return self.__warna

    def set_warna(self, warna):
        if not warna or not warna.strip():
            raise ValueError("Warna hijab tidak boleh kosong.")
        self.__warna = warna.strip()

    def get_bahan(self):
        return self.__bahan

    def set_bahan(self, bahan):
        if not bahan or not bahan.strip():
            raise ValueError("Bahan hijab tidak boleh kosong.")
        self.__bahan = bahan.strip()

    def info(self):
        """Override method info() dari superclass Produk untuk detail hijab."""
        return (
            f"{self.__jenis_produk} | {self._nama_produk} "
            f"({self.__warna}, {self.__bahan}) - Stok: {self._stok}"
        )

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
            id_produk=row["id_produk"],
            nama_produk=cls._ke_teks(row["nama_produk"]),
            jenis_produk=cls._ke_teks(row["jenis_produk"]),
            warna=cls._ke_teks(row["warna"]),
            bahan=cls._ke_teks(row["bahan"]),
            stok=row["stok"],
            id_toko=row["id_toko"],
        )

    # ---------------- CRUD MASTER DATA PRODUK ------------------------------

    @staticmethod
    def select_all():
        """Mengambil seluruh data produk hijab dari database."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id_produk, nama_produk, jenis_produk, warna, bahan, stok, id_toko "
                "FROM produk ORDER BY id_produk ASC"
            )
            return [Hijab._dari_baris(row) for row in cursor.fetchall()]
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def cari(keyword):
        """Mencari produk hijab berdasarkan nama, jenis, warna, atau bahan."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            pola = f"%{keyword.strip()}%"
            sql = (
                "SELECT id_produk, nama_produk, jenis_produk, warna, bahan, stok, id_toko "
                "FROM produk "
                "WHERE nama_produk LIKE %s OR jenis_produk LIKE %s "
                "OR warna LIKE %s OR bahan LIKE %s "
                "ORDER BY id_produk ASC"
            )
            cursor.execute(sql, (pola, pola, pola, pola))
            return [Hijab._dari_baris(row) for row in cursor.fetchall()]
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def select_by_id(id_produk):
        """Mengambil satu objek Hijab berdasarkan id_produk."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id_produk, nama_produk, jenis_produk, warna, bahan, stok, id_toko "
                "FROM produk WHERE id_produk = %s LIMIT 1",
                (id_produk,),
            )
            row = cursor.fetchone()
            return Hijab._dari_baris(row) if row else None
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def insert_data(self):
        """Menyimpan produk hijab baru ke database."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            sql = (
                "INSERT INTO produk (nama_produk, jenis_produk, warna, bahan, stok, id_toko) "
                "VALUES (%s, %s, %s, %s, %s, %s)"
            )
            cursor.execute(
                sql,
                (
                    self._nama_produk,
                    self.__jenis_produk,
                    self.__warna,
                    self.__bahan,
                    self._stok,
                    self._id_toko,
                ),
            )
            conn.commit()
            self._id_produk = cursor.lastrowid
            return True, "Data produk hijab berhasil ditambahkan."
        except Error as err:
            return False, f"Gagal menyimpan produk: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def update_data(self):
        """Memperbarui data produk hijab pada database."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            sql = (
                "UPDATE produk SET nama_produk = %s, jenis_produk = %s, "
                "warna = %s, bahan = %s, stok = %s, id_toko = %s "
                "WHERE id_produk = %s"
            )
            cursor.execute(
                sql,
                (
                    self._nama_produk,
                    self.__jenis_produk,
                    self.__warna,
                    self.__bahan,
                    self._stok,
                    self._id_toko,
                    self._id_produk,
                ),
            )
            conn.commit()
            return True, "Data produk hijab berhasil diperbarui."
        except Error as err:
            return False, f"Gagal memperbarui produk: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def delete_data(id_produk):
        """Menghapus produk berdasarkan id_produk dengan perlindungan foreign key."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM produk WHERE id_produk = %s",
                (id_produk,)
            )
            conn.commit()
            if cursor.rowcount == 0:
                return False, "Data produk tidak ditemukan."
            return True, "Data produk berhasil dihapus."
        except Error as err:
            if err.errno == 1451:
                return (
                    False,
                    "Produk tidak dapat dihapus karena masih memiliki riwayat pengiriman.",
                )
            return False, f"Gagal menghapus produk: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
