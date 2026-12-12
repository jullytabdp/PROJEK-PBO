"""Model transaksi pengiriman dengan banyak produk dalam satu pengiriman."""

from mysql.connector import Error
from model.connectiondb import get_connection
from model.Produk import Hijab
from model.Toko import Toko


class Pengiriman:
    STATUS_VALID = ('Diproses', 'Dikirim', 'Selesai')

    def __init__(
        self,
        id_pengiriman=None,
        id_produk=None,
        id_toko=None,
        tanggal='',
        jumlah=0,
        status='Diproses',
        produk=None,
        toko=None,
        items=None
    ):
        self.__id_pengiriman = id_pengiriman
        self.__id_produk = id_produk
        self.__id_toko = id_toko
        self.__tanggal = str(tanggal)
        self.__jumlah = int(jumlah or 0)
        self.__status = status
        self.__produk = produk
        self.__toko = toko
        self.items = items or []

        # Kompatibilitas dengan pemanggilan lama yang hanya mengirim satu produk.
        if not self.items and id_produk is not None:
            self.items = [{
                'id_produk': int(id_produk),
                'jumlah': int(jumlah)
            }]

    def get_id_pengiriman(self):
        return self.__id_pengiriman

    def get_id_produk(self):
        return self.__id_produk

    def get_id_toko(self):
        return self.__id_toko

    def get_tanggal(self):
        return self.__tanggal

    def get_jumlah(self):
        return self.__jumlah

    def get_status(self):
        return self.__status

    def cek_ketersediaan_stok(self, stok):
        return 0 < self.__jumlah <= int(stok)

    @staticmethod
    def _stok_terkunci(cursor, id_produk):
        cursor.execute(
            """
            SELECT id_produk, nama_produk, jenis_produk,
                   warna, bahan, stok, id_toko
            FROM produk
            WHERE id_produk = %s
            FOR UPDATE
            """,
            (id_produk,)
        )

        row = cursor.fetchone()
        return Hijab._dari_baris(row) if row else None

    @staticmethod
    def _normalisasi_items(items):
        gabung = {}

        for item in items:
            id_produk = int(item['id_produk'])
            jumlah = int(item['jumlah'])

            if jumlah <= 0:
                raise ValueError(
                    'Jumlah setiap produk harus lebih dari 0.'
                )

            gabung[id_produk] = (
                gabung.get(id_produk, 0) + jumlah
            )

        if not gabung:
            raise ValueError('Tambahkan minimal satu produk.')

        return [
            {
                'id_produk': id_produk,
                'jumlah': jumlah
            }
            for id_produk, jumlah in gabung.items()
        ]

    @staticmethod
    def select_relasi():
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        try:
            cur.execute(
                """
                SELECT
                    pg.id_pengiriman,
                    pg.id_toko,
                    tk.nama_toko,
                    pg.tanggal,
                    pg.status,
                    GROUP_CONCAT(
                        CONCAT(pr.nama_produk, ' (', dp.jumlah, ')')
                        ORDER BY pr.nama_produk
                        SEPARATOR ', '
                    ) AS nama_produk,
                    SUM(dp.jumlah) AS jumlah,
                    COUNT(dp.id_detail) AS jumlah_jenis_produk
                FROM pengiriman pg
                JOIN toko tk
                    ON pg.id_toko = tk.id_toko
                JOIN detail_pengiriman dp
                    ON dp.id_pengiriman = pg.id_pengiriman
                JOIN produk pr
                    ON pr.id_produk = dp.id_produk
                GROUP BY
                    pg.id_pengiriman,
                    pg.id_toko,
                    tk.nama_toko,
                    pg.tanggal,
                    pg.status
                ORDER BY pg.id_pengiriman DESC
                """
            )

            return cur.fetchall()

        finally:
            cur.close()
            conn.close()

    @staticmethod
    def select_detail(id_pengiriman):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        try:
            cur.execute(
                """
                SELECT id_produk, jumlah
                FROM detail_pengiriman
                WHERE id_pengiriman = %s
                ORDER BY id_detail
                """,
                (id_pengiriman,)
            )

            return cur.fetchall()

        finally:
            cur.close()
            conn.close()

    @staticmethod
    def select_detail_lengkap(id_pengiriman):
        """Detail item pengiriman beserta nama produk (untuk dialog Lihat Detail)."""
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        try:
            cur.execute(
                """
                SELECT pr.nama_produk, dp.jumlah
                FROM detail_pengiriman dp
                JOIN produk pr
                    ON pr.id_produk = dp.id_produk
                WHERE dp.id_pengiriman = %s
                ORDER BY dp.id_detail
                """,
                (id_pengiriman,)
            )

            return cur.fetchall()

        finally:
            cur.close()
            conn.close()

    def insert_data(self):
        conn = None
        cur = None

        try:
            items = self._normalisasi_items(self.items)

            toko = Toko.select_by_id(self.__id_toko)
            if toko is None:
                return False, 'Toko tujuan tidak ditemukan.'

            conn = get_connection()
            conn.start_transaction()
            cur = conn.cursor(dictionary=True)

            # Kunci dan validasi stok seluruh produk terlebih dahulu.
            produk_terkunci = {}

            for item in items:
                obj = self._stok_terkunci(
                    cur,
                    item['id_produk']
                )

                if obj is None:
                    raise ValueError(
                        f"Produk ID {item['id_produk']} tidak ditemukan."
                    )

                if item['jumlah'] > obj.get_stok():
                    raise ValueError(
                        f"Stok {obj.get_nama_produk()} tidak mencukupi. "
                        f"Tersedia {obj.get_stok()}, "
                        f"diminta {item['jumlah']}."
                    )

                produk_terkunci[item['id_produk']] = obj

            # Simpan data utama pengiriman.
            pertama = items[0]

            cur.execute(
                """
                INSERT INTO pengiriman
                    (id_produk, id_toko, tanggal, jumlah, status)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    pertama['id_produk'],
                    self.__id_toko,
                    self.__tanggal,
                    pertama['jumlah'],
                    self.__status
                )
            )

            self.__id_pengiriman = cur.lastrowid

            # Simpan semua detail produk dan kurangi stok.
            for item in items:
                obj = produk_terkunci[item['id_produk']]

                obj.kurangi_stok(item['jumlah'])

                cur.execute(
                    """
                    INSERT INTO detail_pengiriman
                        (id_pengiriman, id_produk, jumlah)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        self.__id_pengiriman,
                        item['id_produk'],
                        item['jumlah']
                    )
                )

                cur.execute(
                    """
                    UPDATE produk
                    SET stok = %s
                    WHERE id_produk = %s
                    """,
                    (
                        obj.get_stok(),
                        item['id_produk']
                    )
                )

            conn.commit()

            return True, (
                f'Pengiriman dengan {len(items)} jenis produk '
                f'ke {toko.get_nama_toko()} berhasil disimpan.'
            )

        except (Error, ValueError) as e:
            if conn:
                conn.rollback()

            return False, f'Gagal menyimpan pengiriman: {e}'

        finally:
            if cur:
                cur.close()

            if conn and conn.is_connected():
                conn.close()

    def update_data(self):
        conn = None
        cur = None

        try:
            items = self._normalisasi_items(self.items)

            conn = get_connection()
            conn.start_transaction()
            cur = conn.cursor(dictionary=True)

            cur.execute(
                """
                SELECT id_pengiriman
                FROM pengiriman
                WHERE id_pengiriman = %s
                FOR UPDATE
                """,
                (self.__id_pengiriman,)
            )

            if not cur.fetchone():
                raise ValueError(
                    'Data pengiriman tidak ditemukan.'
                )

            # Ambil detail lama.
            cur.execute(
                """
                SELECT id_produk, jumlah
                FROM detail_pengiriman
                WHERE id_pengiriman = %s
                FOR UPDATE
                """,
                (self.__id_pengiriman,)
            )

            lama = cur.fetchall()

            # Hitung perubahan stok.
            perubahan = {}

            for row in lama:
                pid = row['id_produk']
                perubahan[pid] = (
                    perubahan.get(pid, 0) - int(row['jumlah'])
                )

            for row in items:
                pid = row['id_produk']
                perubahan[pid] = (
                    perubahan.get(pid, 0) + int(row['jumlah'])
                )

            objek = {}

            for pid, delta in perubahan.items():
                obj = self._stok_terkunci(cur, pid)

                if obj is None:
                    raise ValueError(
                        f'Produk ID {pid} tidak ditemukan.'
                    )

                stok_baru = obj.get_stok() - delta

                if stok_baru < 0:
                    raise ValueError(
                        f'Stok {obj.get_nama_produk()} tidak mencukupi.'
                    )

                objek[pid] = (obj, stok_baru)

            # Ganti semua detail lama dengan detail baru.
            cur.execute(
                """
                DELETE FROM detail_pengiriman
                WHERE id_pengiriman = %s
                """,
                (self.__id_pengiriman,)
            )

            for item in items:
                cur.execute(
                    """
                    INSERT INTO detail_pengiriman
                        (id_pengiriman, id_produk, jumlah)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        self.__id_pengiriman,
                        item['id_produk'],
                        item['jumlah']
                    )
                )

            # Perbarui stok produk.
            for pid, (obj, stok) in objek.items():
                cur.execute(
                    """
                    UPDATE produk
                    SET stok = %s
                    WHERE id_produk = %s
                    """,
                    (stok, pid)
                )

            pertama = items[0]

            # Perbarui data utama pengiriman.
            cur.execute(
                """
                UPDATE pengiriman
                SET id_produk = %s,
                    id_toko = %s,
                    tanggal = %s,
                    jumlah = %s,
                    status = %s
                WHERE id_pengiriman = %s
                """,
                (
                    pertama['id_produk'],
                    self.__id_toko,
                    self.__tanggal,
                    pertama['jumlah'],
                    self.__status,
                    self.__id_pengiriman
                )
            )

            conn.commit()

            return True, (
                'Data pengiriman dan stok produk '
                'berhasil diperbarui.'
            )

        except (Error, ValueError) as e:
            if conn:
                conn.rollback()

            return False, f'Gagal memperbarui pengiriman: {e}'

        finally:
            if cur:
                cur.close()

            if conn and conn.is_connected():
                conn.close()

    @staticmethod
    def ubah_status(id_pengiriman, status_baru):
        if status_baru not in Pengiriman.STATUS_VALID:
            return False, 'Status pengiriman tidak valid.'

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute(
                """
                UPDATE pengiriman
                SET status = %s
                WHERE id_pengiriman = %s
                """,
                (status_baru, id_pengiriman)
            )

            conn.commit()

            return True, 'Status pengiriman berhasil diperbarui.'

        except Error as e:
            conn.rollback()
            return False, f'Gagal memperbarui status: {e}'

        finally:
            cur.close()
            conn.close()

    @staticmethod
    def delete_data(id_pengiriman):
        conn = None
        cur = None

        try:
            conn = get_connection()
            conn.start_transaction()
            cur = conn.cursor(dictionary=True)

            # Ambil semua produk dalam pengiriman.
            cur.execute(
                """
                SELECT id_produk, jumlah
                FROM detail_pengiriman
                WHERE id_pengiriman = %s
                FOR UPDATE
                """,
                (id_pengiriman,)
            )

            rows = cur.fetchall()

            # Kembalikan stok setiap produk.
            for row in rows:
                obj = Pengiriman._stok_terkunci(
                    cur,
                    row['id_produk']
                )

                if obj:
                    obj.kembalikan_stok(row['jumlah'])

                    cur.execute(
                        """
                        UPDATE produk
                        SET stok = %s
                        WHERE id_produk = %s
                        """,
                        (
                            obj.get_stok(),
                            row['id_produk']
                        )
                    )

            cur.execute(
                """
                DELETE FROM detail_pengiriman
                WHERE id_pengiriman = %s
                """,
                (id_pengiriman,)
            )

            cur.execute(
                """
                DELETE FROM pengiriman
                WHERE id_pengiriman = %s
                """,
                (id_pengiriman,)
            )

            conn.commit()

            return True, (
                'Pengiriman berhasil dihapus dan '
                'seluruh stok produk dikembalikan.'
            )

        except (Error, ValueError) as e:
            if conn:
                conn.rollback()

            return False, f'Gagal menghapus pengiriman: {e}'

        finally:
            if cur:
                cur.close()

            if conn and conn.is_connected():
                conn.close()
