from PyQt5 import QtCore, QtWidgets

from controller.dialog_pengguna import (
    Dialog_tambah_pengguna,
    Dialog_ubah_pengguna
)
from controller.dialog_pengiriman import (
    Dialog_tambah_pengiriman,
    Dialog_ubah_pengiriman
)
from controller.dialog_detail_pengiriman import DetailPengirimanDialog
from controller.dialog_produk import (
    Dialog_tambah_produk,
    Dialog_ubah_produk
)
from controller.dialog_toko import (
    Dialog_tambah_toko,
    Dialog_ubah_toko
)

from model.Pengguna import Pengguna
from model.Pengiriman import Pengiriman
from model.Produk import Hijab
from model.Toko import Toko

from ui import tema
from ui.dashboard_admin import Ui_MainWindow as AdminUI


class HalamanAdmin(QtWidgets.QMainWindow, AdminUI):
    """Dashboard utama khusus Admin."""

    def __init__(self, current_user=None, on_logout=None):
        super().__init__()
        self.setupUi(self)

        self.current_user = current_user
        self.on_logout = on_logout

        if self.current_user:
            self.lbl_user_info.setText(
                f"Login: {self.current_user.get_nama_lengkap()} "
                f"({self.current_user.get_role()})"
            )

        self._atur_tabel()
        self._buat_tombol_lihat_detail()
        self._hubungkan_sinyal()
        self.muat_semua_tabel()

    # ---------------- PENGATURAN TABEL ----------------

    def _atur_tabel(self):
        # Tabel Produk
        self.tbl_produk.setColumnCount(6)
        self.tbl_produk.setHorizontalHeaderLabels([
            "ID",
            "Nama Produk",
            "Jenis",
            "Warna",
            "Bahan",
            "Stok"
        ])

        self.tbl_produk.verticalHeader().setVisible(False)

        h_produk = self.tbl_produk.horizontalHeader()
        h_produk.setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeToContents
        )
        h_produk.setSectionResizeMode(
            1,
            QtWidgets.QHeaderView.Stretch
        )

        # Tabel Toko
        self.tbl_toko.setColumnCount(4)
        self.tbl_toko.setHorizontalHeaderLabels([
            "ID",
            "Nama Toko",
            "Alamat",
            "No. HP"
        ])

        self.tbl_toko.verticalHeader().setVisible(False)

        h_toko = self.tbl_toko.horizontalHeader()
        h_toko.setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeToContents
        )
        h_toko.setSectionResizeMode(
            1,
            QtWidgets.QHeaderView.Stretch
        )
        h_toko.setSectionResizeMode(
            2,
            QtWidgets.QHeaderView.Stretch
        )

        # Tabel Pengiriman dengan banyak produk
        self.tbl_pengiriman.setColumnCount(6)
        self.tbl_pengiriman.setHorizontalHeaderLabels([
            "ID",
            "Daftar Produk",
            "Toko Tujuan",
            "Tanggal",
            "Total Jumlah",
            "Status"
        ])

        self.tbl_pengiriman.verticalHeader().setVisible(False)

        h_kirim = self.tbl_pengiriman.horizontalHeader()
        h_kirim.setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeToContents
        )
        h_kirim.setSectionResizeMode(
            1,
            QtWidgets.QHeaderView.Stretch
        )
        h_kirim.setSectionResizeMode(
            2,
            QtWidgets.QHeaderView.Stretch
        )

        # Tabel Pengguna
        self.tbl_pengguna.setColumnCount(4)
        self.tbl_pengguna.setHorizontalHeaderLabels([
            "ID",
            "Nama Lengkap",
            "Username",
            "Role"
        ])

        self.tbl_pengguna.verticalHeader().setVisible(False)

        h_user = self.tbl_pengguna.horizontalHeader()
        h_user.setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeToContents
        )
        h_user.setSectionResizeMode(
            1,
            QtWidgets.QHeaderView.Stretch
        )
        h_user.setSectionResizeMode(
            2,
            QtWidgets.QHeaderView.Stretch
        )

    # ---------------- TOMBOL LIHAT DETAIL (dibuat lewat kode) ----------------

    def _buat_tombol_lihat_detail(self):
        """Membuat tombol 'Lihat Detail' sejajar dengan tombol pengiriman lain
        tanpa mengubah file ui."""
        self.btn_lihat_pengiriman = QtWidgets.QPushButton(
            "Lihat Detail",
            self.tab_pengiriman
        )
        self.btn_lihat_pengiriman.setCursor(
            QtCore.Qt.PointingHandCursor
        )

        layout = self.horizontalLayout_btn_pengiriman
        idx = layout.indexOf(self.btn_hapus_pengiriman)
        layout.insertWidget(idx + 1, self.btn_lihat_pengiriman)

    # ---------------- HUBUNGKAN TOMBOL ----------------

    def _hubungkan_sinyal(self):
        self.btn_logout.clicked.connect(self.logout)

        # Produk
        self.btn_cari_produk.clicked.connect(self.cari_produk)
        self.txt_cari_produk.returnPressed.connect(
            self.cari_produk
        )
        self.btn_reset_cari_produk.clicked.connect(
            self.reset_cari_produk
        )
        self.btn_tambah_produk.clicked.connect(
            self.tambah_produk
        )
        self.btn_ubah_produk.clicked.connect(
            self.ubah_produk
        )
        self.btn_hapus_produk.clicked.connect(
            self.hapus_produk
        )

        # Toko
        self.btn_tambah_toko.clicked.connect(
            self.tambah_toko
        )
        self.btn_ubah_toko.clicked.connect(
            self.ubah_toko
        )
        self.btn_hapus_toko.clicked.connect(
            self.hapus_toko
        )

        # Pengiriman
        self.btn_tambah_pengiriman.clicked.connect(
            self.tambah_pengiriman
        )
        self.btn_ubah_pengiriman.clicked.connect(
            self.ubah_pengiriman
        )
        self.btn_hapus_pengiriman.clicked.connect(
            self.hapus_pengiriman
        )
        self.btn_lihat_pengiriman.clicked.connect(
            self.lihat_detail_pengiriman
        )
        self.tbl_pengiriman.doubleClicked.connect(
            self.lihat_detail_pengiriman
        )

        # Pengguna
        self.btn_tambah_pengguna.clicked.connect(
            self.tambah_pengguna
        )
        self.btn_ubah_pengguna.clicked.connect(
            self.ubah_pengguna
        )
        self.btn_hapus_pengguna.clicked.connect(
            self.hapus_pengguna
        )

    def muat_semua_tabel(self):
        self.tampil_tabel_produk()
        self.tampil_tabel_toko()
        self.tampil_tabel_pengiriman()
        self.tampil_tabel_pengguna()

    # ==================================================
    # CRUD MASTER DATA PRODUK
    # ==================================================

    def tampil_tabel_produk(self, data=None):
        try:
            daftar = (
                data
                if data is not None
                else Hijab.select_all()
            )

        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self,
                "Kesalahan Database",
                f"Gagal memuat data produk: {err}"
            )
            return

        self.tbl_produk.setRowCount(0)

        for row, hijab in enumerate(daftar):
            self.tbl_produk.insertRow(row)

            nilai = [
                str(hijab.get_id_produk()),
                hijab.get_nama_produk(),
                hijab.get_jenis_produk(),
                hijab.get_warna(),
                hijab.get_bahan(),
                str(hijab.get_stok())
            ]

            for col, teks in enumerate(nilai):
                self.tbl_produk.setItem(
                    row,
                    col,
                    QtWidgets.QTableWidgetItem(str(teks))
                )

    def cari_produk(self):
        keyword = self.txt_cari_produk.text().strip()

        if not keyword:
            self.tampil_tabel_produk()
            return

        try:
            hasil = Hijab.cari(keyword)
            self.tampil_tabel_produk(hasil)

        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self,
                "Kesalahan Database",
                f"Gagal mencari produk: {err}"
            )

    def reset_cari_produk(self):
        self.txt_cari_produk.clear()
        self.tampil_tabel_produk()

    def tambah_produk(self):
        dialog = Dialog_tambah_produk(self)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.tampil_tabel_produk()

    def ubah_produk(self):
        row = self.tbl_produk.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris produk terlebih dahulu!"
            )
            return

        id_produk_terpilih = int(self.tbl_produk.item(row, 0).text())
        produk_db = Hijab.select_by_id(id_produk_terpilih)

        dialog = Dialog_ubah_produk(
            id_toko=produk_db.get_id_toko() if produk_db else None,
            id_produk=self.tbl_produk.item(row, 0).text(),
            nama=self.tbl_produk.item(row, 1).text(),
            jenis=self.tbl_produk.item(row, 2).text(),
            warna=self.tbl_produk.item(row, 3).text(),
            bahan=self.tbl_produk.item(row, 4).text(),
            stok=self.tbl_produk.item(row, 5).text(),
            parent=self
        )

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.tampil_tabel_produk()
            self.tampil_tabel_pengiriman()

    def hapus_produk(self):
        row = self.tbl_produk.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris produk yang akan dihapus!"
            )
            return

        id_produk = int(
            self.tbl_produk.item(row, 0).text()
        )

        reply = QtWidgets.QMessageBox.question(
            self,
            "Konfirmasi",
            "Yakin ingin menghapus data produk ini?",
            QtWidgets.QMessageBox.Yes |
            QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            sukses, pesan = Hijab.delete_data(id_produk)

            if sukses:
                QtWidgets.QMessageBox.information(
                    self,
                    "Sukses",
                    pesan
                )
                self.tampil_tabel_produk()
                self.tampil_tabel_pengiriman()

            else:
                QtWidgets.QMessageBox.warning(
                    self,
                    "Gagal",
                    pesan
                )

    # ==================================================
    # CRUD MASTER DATA TOKO
    # ==================================================

    def tampil_tabel_toko(self):
        try:
            daftar = Toko.select_data()

        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self,
                "Kesalahan Database",
                f"Gagal memuat data toko: {err}"
            )
            return

        self.tbl_toko.setRowCount(0)

        for row, toko in enumerate(daftar):
            self.tbl_toko.insertRow(row)

            nilai = [
                str(toko.get_id_toko()),
                toko.get_nama_toko(),
                toko.get_alamat(),
                toko.get_no_hp()
            ]

            for col, teks in enumerate(nilai):
                self.tbl_toko.setItem(
                    row,
                    col,
                    QtWidgets.QTableWidgetItem(str(teks))
                )

    def tambah_toko(self):
        dialog = Dialog_tambah_toko(self)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.tampil_tabel_toko()

    def ubah_toko(self):
        row = self.tbl_toko.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris toko terlebih dahulu!"
            )
            return

        dialog = Dialog_ubah_toko(
            id_toko=self.tbl_toko.item(row, 0).text(),
            nama_toko=self.tbl_toko.item(row, 1).text(),
            alamat=self.tbl_toko.item(row, 2).text(),
            no_hp=self.tbl_toko.item(row, 3).text(),
            parent=self
        )

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.tampil_tabel_toko()
            self.tampil_tabel_pengiriman()

    def hapus_toko(self):
        row = self.tbl_toko.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris toko yang akan dihapus!"
            )
            return

        id_toko = int(
            self.tbl_toko.item(row, 0).text()
        )

        reply = QtWidgets.QMessageBox.question(
            self,
            "Konfirmasi",
            "Yakin ingin menghapus data toko ini?",
            QtWidgets.QMessageBox.Yes |
            QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            sukses, pesan = Toko.delete_data(id_toko)

            if sukses:
                QtWidgets.QMessageBox.information(
                    self,
                    "Sukses",
                    pesan
                )
                self.tampil_tabel_toko()
                self.tampil_tabel_pengiriman()

            else:
                QtWidgets.QMessageBox.warning(
                    self,
                    "Gagal",
                    pesan
                )

    # ==================================================
    # CRUD PENGIRIMAN MULTI PRODUK
    # ==================================================

    def tampil_tabel_pengiriman(self):
        try:
            daftar = Pengiriman.select_relasi()

        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self,
                "Kesalahan Database",
                f"Gagal memuat data pengiriman: {err}"
            )
            return

        self.tbl_pengiriman.setRowCount(0)

        for row, item in enumerate(daftar):
            self.tbl_pengiriman.insertRow(row)

            item_id = QtWidgets.QTableWidgetItem(
                str(item["id_pengiriman"])
            )

            # Nama seluruh produk dalam satu pengiriman.
            item_produk = QtWidgets.QTableWidgetItem(
                str(item["nama_produk"])
            )

            item_toko = QtWidgets.QTableWidgetItem(
                str(item["nama_toko"])
            )

            # Simpan ID toko untuk proses edit.
            item_toko.setData(
                QtCore.Qt.UserRole,
                item["id_toko"]
            )

            item_tanggal = QtWidgets.QTableWidgetItem(
                str(item["tanggal"])
            )

            item_jumlah = QtWidgets.QTableWidgetItem(
                str(item["jumlah"])
            )

            item_status = QtWidgets.QTableWidgetItem(
                str(item["status"])
            )
            tema.beri_warna_status(item_status)

            data = [
                item_id,
                item_produk,
                item_toko,
                item_tanggal,
                item_jumlah,
                item_status
            ]

            for col, cell in enumerate(data):
                self.tbl_pengiriman.setItem(
                    row,
                    col,
                    cell
                )

    def tambah_pengiriman(self):
        dialog = Dialog_tambah_pengiriman(self)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.tampil_tabel_pengiriman()
            self.tampil_tabel_produk()

    def ubah_pengiriman(self):
        row = self.tbl_pengiriman.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris pengiriman terlebih dahulu!"
            )
            return

        id_pengiriman = int(
            self.tbl_pengiriman.item(row, 0).text()
        )

        id_toko = self.tbl_pengiriman.item(
            row,
            2
        ).data(QtCore.Qt.UserRole)

        tanggal = self.tbl_pengiriman.item(
            row,
            3
        ).text()

        status = self.tbl_pengiriman.item(
            row,
            5
        ).text()

        dialog = Dialog_ubah_pengiriman(
            id_pengiriman=id_pengiriman,
            id_toko=id_toko,
            tanggal=tanggal,
            status=status,
            parent=self
        )

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.tampil_tabel_pengiriman()
            self.tampil_tabel_produk()

    def hapus_pengiriman(self):
        row = self.tbl_pengiriman.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris pengiriman yang akan dihapus!"
            )
            return

        id_pengiriman = int(
            self.tbl_pengiriman.item(row, 0).text()
        )

        # Ambil status dari baris yang dipilih.
        status = self.tbl_pengiriman.item(row, 5).text().strip()

        # Pengiriman berstatus Dikirim atau Selesai tidak boleh dihapus.
        # Penolakan dilakukan sebelum dialog konfirmasi ditampilkan.
        if status != "Diproses":
            QtWidgets.QMessageBox.warning(
                self,
                "Aksi Ditolak",
                (
                    f"Pengiriman dengan status '{status}' tidak dapat dihapus. "
                    "Hanya pengiriman berstatus 'Diproses' yang dapat dihapus."
                )
            )
            return

        # Konfirmasi hanya muncul untuk pengiriman berstatus Diproses.
        reply = QtWidgets.QMessageBox.question(
            self,
            "Konfirmasi",
            (
                "Yakin ingin menghapus data pengiriman ini? "
                "Stok seluruh produk akan dikembalikan."
            ),
            QtWidgets.QMessageBox.Yes |
            QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            sukses, pesan = Pengiriman.delete_data(
                id_pengiriman
            )

            if sukses:
                QtWidgets.QMessageBox.information(
                    self,
                    "Sukses",
                    pesan
                )

                self.tampil_tabel_pengiriman()
                self.tampil_tabel_produk()

            else:
                QtWidgets.QMessageBox.warning(
                    self,
                    "Gagal",
                    pesan
                )

    def lihat_detail_pengiriman(self):
        row = self.tbl_pengiriman.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris pengiriman terlebih dahulu!"
            )
            return

        id_pengiriman = int(
            self.tbl_pengiriman.item(row, 0).text()
        )

        try:
            detail = Pengiriman.select_detail_lengkap(id_pengiriman)

        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self,
                "Kesalahan Database",
                f"Gagal memuat detail pengiriman: {err}"
            )
            return

        info = {
            "id": id_pengiriman,
            "toko": self.tbl_pengiriman.item(row, 2).text(),
            "tanggal": self.tbl_pengiriman.item(row, 3).text(),
            "status": self.tbl_pengiriman.item(row, 5).text(),
        }
        items = [(d["nama_produk"], d["jumlah"]) for d in detail]

        DetailPengirimanDialog(info, items, self).exec_()

    # ==================================================
    # CRUD MASTER DATA PENGGUNA
    # ==================================================

    def tampil_tabel_pengguna(self):
        try:
            daftar = Pengguna.select_data()

        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self,
                "Kesalahan Database",
                f"Gagal memuat data pengguna: {err}"
            )
            return

        self.tbl_pengguna.setRowCount(0)

        for row, user in enumerate(daftar):
            self.tbl_pengguna.insertRow(row)

            nilai = [
                str(user.get_id_pengguna()),
                user.get_nama_lengkap(),
                user.get_username(),
                user.get_role()
            ]

            for col, teks in enumerate(nilai):
                self.tbl_pengguna.setItem(
                    row,
                    col,
                    QtWidgets.QTableWidgetItem(str(teks))
                )

    def tambah_pengguna(self):
        dialog = Dialog_tambah_pengguna(self)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.tampil_tabel_pengguna()

    def ubah_pengguna(self):
        row = self.tbl_pengguna.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris pengguna terlebih dahulu!"
            )
            return

        dialog = Dialog_ubah_pengguna(
            id_pengguna=self.tbl_pengguna.item(row, 0).text(),
            nama_lengkap=self.tbl_pengguna.item(row, 1).text(),
            username=self.tbl_pengguna.item(row, 2).text(),
            role=self.tbl_pengguna.item(row, 3).text(),
            parent=self
        )

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.tampil_tabel_pengguna()

    def hapus_pengguna(self):
        row = self.tbl_pengguna.currentRow()

        if row < 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Pilih baris pengguna yang akan dihapus!"
            )
            return

        id_pengguna = int(
            self.tbl_pengguna.item(row, 0).text()
        )

        if (
            self.current_user
            and id_pengguna == self.current_user.get_id_pengguna()
        ):
            QtWidgets.QMessageBox.warning(
                self,
                "Aksi Ditolak",
                "Tidak dapat menghapus akun yang sedang digunakan untuk login."
            )
            return

        reply = QtWidgets.QMessageBox.question(
            self,
            "Konfirmasi",
            "Yakin ingin menghapus data pengguna ini?",
            QtWidgets.QMessageBox.Yes |
            QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            sukses, pesan = Pengguna.delete_data(id_pengguna)

            if sukses:
                QtWidgets.QMessageBox.information(
                    self,
                    "Sukses",
                    pesan
                )
                self.tampil_tabel_pengguna()

            else:
                QtWidgets.QMessageBox.warning(
                    self,
                    "Gagal",
                    pesan
                )

    # ---------------- LOGOUT ----------------

    def logout(self):
        reply = QtWidgets.QMessageBox.question(
            self,
            "Konfirmasi",
            "Yakin ingin logout?",
            QtWidgets.QMessageBox.Yes |
            QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            self.close()

            if callable(self.on_logout):
                self.on_logout()
