"""Modul model Pengguna untuk autentikasi dan pengelolaan akun."""

from mysql.connector import Error
from model.connectiondb import get_connection


class Pengguna:
    """Merepresentasikan entitas pengguna dengan enkapsulasi atribut."""

    ROLE_VALID = ("Admin", "StafGudang")

    def __init__(
        self,
        id_pengguna=None,
        nama_lengkap="",
        username="",
        password="",
        role="StafGudang",
    ):
        self.__id_pengguna = id_pengguna
        self.__nama_lengkap = nama_lengkap.strip()
        self.__username = username.strip()
        self.__password = password
        self.__role = role.strip()

    def get_id_pengguna(self):
        return self.__id_pengguna

    def set_id_pengguna(self, id_pengguna):
        self.__id_pengguna = id_pengguna

    def get_nama_lengkap(self):
        return self.__nama_lengkap

    def set_nama_lengkap(self, nama_lengkap):
        if not nama_lengkap or not nama_lengkap.strip():
            raise ValueError("Nama lengkap tidak boleh kosong.")
        self.__nama_lengkap = nama_lengkap.strip()

    def get_username(self):
        return self.__username

    def set_username(self, username):
        if not username or not username.strip():
            raise ValueError("Username tidak boleh kosong.")
        self.__username = username.strip()

    def set_password(self, password):
        if not password:
            raise ValueError("Password tidak boleh kosong.")
        self.__password = password

    def get_role(self):
        return self.__role

    def set_role(self, role):
        if role not in self.ROLE_VALID:
            raise ValueError("Role harus 'Admin' atau 'StafGudang'.")
        self.__role = role

    def cek_password(self, pw):
        """Memvalidasi kecocokan password pengguna."""
        return self.__password == pw

    def is_admin(self):
        """Mengembalikan True jika pengguna berperan sebagai Admin."""
        return self.__role == "Admin"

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
            id_pengguna=row["id_pengguna"],
            nama_lengkap=cls._ke_teks(row["nama_lengkap"]),
            username=cls._ke_teks(row["username"]),
            password=cls._ke_teks(row["password"]),
            role=cls._ke_teks(row["role"]),
        )

    @staticmethod
    def login(username, password):
        """Memeriksa kredensial login ke tabel pengguna."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            sql = (
                "SELECT id_pengguna, nama_lengkap, username, password, role "
                "FROM pengguna WHERE username = %s LIMIT 1"
            )
            cursor.execute(sql, (username.strip(),))
            row = cursor.fetchone()
            if not row:
                return None, "Username tidak ditemukan."
            pengguna = Pengguna._dari_baris(row)
            if not pengguna.cek_password(password):
                return None, "Password yang Anda masukkan salah."
            return pengguna, "Login berhasil."
        except Exception as err:
            return None, f"Kesalahan database saat login: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def select_data():
        """Mengambil seluruh data pengguna dari database."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id_pengguna, nama_lengkap, username, password, role "
                "FROM pengguna ORDER BY id_pengguna ASC"
            )
            return [Pengguna._dari_baris(row) for row in cursor.fetchall()]
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def insert_data(self):
        """Menyimpan pengguna baru ke database."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            sql = (
                "INSERT INTO pengguna (nama_lengkap, username, password, role) "
                "VALUES (%s, %s, %s, %s)"
            )
            cursor.execute(
                sql,
                (self.__nama_lengkap, self.__username, self.__password, self.__role),
            )
            conn.commit()
            self.__id_pengguna = cursor.lastrowid
            return True, "Data pengguna berhasil ditambahkan."
        except Error as err:
            if err.errno == 1062:
                return False, f"Username '{self.__username}' sudah digunakan."
            return False, f"Gagal menyimpan pengguna: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def update_data(self, password_baru=None):
        """Memperbarui data pengguna; password hanya diubah jika diisi."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if password_baru:
                self.set_password(password_baru)
                sql = (
                    "UPDATE pengguna SET nama_lengkap = %s, username = %s, "
                    "password = %s, role = %s WHERE id_pengguna = %s"
                )
                params = (
                    self.__nama_lengkap,
                    self.__username,
                    self.__password,
                    self.__role,
                    self.__id_pengguna,
                )
            else:
                sql = (
                    "UPDATE pengguna SET nama_lengkap = %s, username = %s, "
                    "role = %s WHERE id_pengguna = %s"
                )
                params = (
                    self.__nama_lengkap,
                    self.__username,
                    self.__role,
                    self.__id_pengguna,
                )
            cursor.execute(sql, params)
            conn.commit()
            return True, "Data pengguna berhasil diperbarui."
        except Error as err:
            if err.errno == 1062:
                return False, f"Username '{self.__username}' sudah digunakan."
            return False, f"Gagal mengubah pengguna: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def delete_data(id_pengguna):
        """Menghapus pengguna berdasarkan id_pengguna."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM pengguna WHERE id_pengguna = %s", (id_pengguna,))
            conn.commit()
            if cursor.rowcount == 0:
                return False, "Data pengguna tidak ditemukan."
            return True, "Data pengguna berhasil dihapus."
        except Error as err:
            return False, f"Gagal menghapus pengguna: {err}"
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
