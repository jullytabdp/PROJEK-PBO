<<<<<<< HEAD
"""Controller halaman Dashboard Staf Gudang.

Hak akses: lihat/cari Produk, lihat Toko, serta lihat, tambah, dan ubah status Pengiriman
(tanpa Hapus).
"""
=======

"""Controller halaman Dashboard Staf Gudang (lihat Produk/Toko, kelola Pengiriman)."""
>>>>>>> dfd77be (Perbaikan fitur pengiriman)

from PyQt5 import QtCore, QtWidgets

from controller.dialog_pengiriman import (
    Dialog_tambah_pengiriman,
    Dialog_ubah_status_pengiriman,
)

from model.Pengiriman import Pengiriman
from model.Produk import Hijab
from model.Toko import Toko

from ui.dashboard_staf import Ui_MainWindow as StafUI


class HalamanStaf(QtWidgets.QMainWindow, StafUI):
    """Dashboard utama khusus Staf Gudang."""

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

        # Staf tidak boleh menghapus pengiriman dan hanya boleh mengubah status.
        self.btn_hapus_pengiriman.hide()
        self.btn_ubah_pengiriman.setText("Ubah Status")

        self._atur_tabel()
        self._hubungkan_sinyal()
        self.muat_semua_tabel()

    def _atur_tabel(self):
        # Tabel Produk (read-only)
<<<<<<< HEAD
        self.tbl_produk.setColumnCount(7)
        self.tbl_produk.setHorizontalHeaderLabels(
            ["ID", "Nama Produk", "Jenis", "Warna", "Bahan", "Stok", "Info Produk"]
        )
=======
        self.tbl_produk.setColumnCount(6)
        self.tbl_produk.setHorizontalHeaderLabels([
            "ID",
            "Nama Produk",
            "Jenis",
            "Warna",
            "Bahan",
            "Stok"
        ])

>>>>>>> dfd77be (Perbaikan fitur pengiriman)
        self.tbl_produk.verticalHeader().setVisible(False)

        h_produk = self.tbl_produk.horizontalHeader()
<<<<<<< HEAD
        h_produk.setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        h_produk.setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        h_produk.setSectionResizeMode(6, QtWidgets.QHeaderView.Stretch)
=======
        h_produk.setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeToContents
        )
        h_produk.setSectionResizeMode(
            1,
            QtWidgets.QHeaderView.Stretch
        )
>>>>>>> dfd77be (Perbaikan fitur pengiriman)

        # Tabel Toko (read-only)
        self.tbl_toko.setColumnCount(4)
        self.tbl_toko.setHorizontalHeaderLabels([
            "ID",
            "Nama Toko",
            "Alamat",
            "No. HP"
        ])

<<<<<<< HEAD
        # Tabel Pengiriman (lihat, tambah, ubah status)
        self.tbl_pengiriman.setColumnCount(6)
        self.tbl_pengiriman.setHorizontalHeaderLabels(
            ["ID", "Nama Produk", "Toko Tujuan", "Tanggal", "Jumlah", "Status"]
=======
        self.tbl_toko.verticalHeader().setVisible(False)

        h_toko = self.tbl_toko.horizontalHeader()
        h_toko.setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeToContents
>>>>>>> dfd77be (Perbaikan fitur pengiriman)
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

    def _hubungkan_sinyal(self):
        self.btn_logout.clicked.connect(self.logout)

        # Produk (cari saja)
        self.btn_cari_produk.clicked.connect(self.cari_produk)
        self.txt_cari_produk.returnPressed.connect(
            self.cari_produk
        )
        self.btn_reset_cari_produk.clicked.connect(
            self.reset_cari_produk
        )

<<<<<<< HEAD
        # Pengiriman (lihat, tambah, ubah status)
        self.btn_tambah_pengiriman.clicked.connect(self.tambah_pengiriman)
        self.btn_ubah_pengiriman.clicked.connect(self.ubah_pengiriman)
=======
        # Pengiriman (kelola penuh)
        self.btn_tambah_pengiriman.clicked.connect(
            self.tambah_pengiriman
        )
        self.btn_ubah_pengiriman.clicked.connect(
            self.ubah_pengiriman
        )
        self.btn_hapus_pengiriman.clicked.connect(
            self.hapus_pengiriman
        )
>>>>>>> dfd77be (Perbaikan fitur pengiriman)

    def muat_semua_tabel(self):
        self.tampil_tabel_produk()
        self.tampil_tabel_toko()
        self.tampil_tabel_pengiriman()

    # ---------------- TABEL PRODUK ----------------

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
                str(hijab.get_stok()),
                hijab.info(),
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

    # ---------------- TABEL TOKO ----------------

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
                toko.get_no_hp(),
            ]

            for col, teks in enumerate(nilai):
                self.tbl_toko.setItem(
                    row,
                    col,
                    QtWidgets.QTableWidgetItem(str(teks))
                )

    # ---------------- CRUD PENGIRIMAN ----------------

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

            # Berisi gabungan nama beberapa produk.
            item_produk = QtWidgets.QTableWidgetItem(
                str(item["nama_produk"])
            )

            item_toko = QtWidgets.QTableWidgetItem(
                str(item["nama_toko"])
            )

            # Simpan ID toko untuk proses ubah pengiriman.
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
<<<<<<< HEAD
                self, "Peringatan", "Pilih baris pengiriman yang statusnya akan diubah!"
            )
            return
        dialog = Dialog_ubah_status_pengiriman(
            id_pengiriman=self.tbl_pengiriman.item(row, 0).text(),
            id_produk=self.tbl_pengiriman.item(row, 1).data(QtCore.Qt.UserRole),
            id_toko=self.tbl_pengiriman.item(row, 2).data(QtCore.Qt.UserRole),
            tanggal=self.tbl_pengiriman.item(row, 3).text(),
            jumlah=self.tbl_pengiriman.item(row, 4).text(),
            status=self.tbl_pengiriman.item(row, 5).text(),
            parent=self,
=======
                self,
                "Peringatan",
                "Pilih baris pengiriman terlebih dahulu!"
            )
            return

        id_pengiriman = int(
            self.tbl_pengiriman.item(row, 0).text()
>>>>>>> dfd77be (Perbaikan fitur pengiriman)
        )

        id_toko = self.tbl_pengiriman.item(
            row, 2
        ).data(QtCore.Qt.UserRole)

        tanggal = self.tbl_pengiriman.item(
            row, 3
        ).text()

        status = self.tbl_pengiriman.item(
            row, 5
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

<<<<<<< HEAD
=======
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

    # ---------------- LOGOUT ----------------

>>>>>>> dfd77be (Perbaikan fitur pengiriman)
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
