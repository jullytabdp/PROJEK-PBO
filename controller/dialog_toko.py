"""Controller dialog tambah dan ubah data toko."""

from PyQt5 import QtWidgets
from model.Toko import Toko
from ui.tambah_toko import Ui_Dialog as TambahTokoUI
from ui.ubah_toko import Ui_Dialog as UbahTokoUI


class Dialog_tambah_toko(QtWidgets.QDialog, TambahTokoUI):
    """Dialog untuk menambahkan toko tujuan distribusi."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.btn_simpan.clicked.connect(self.simpan_data)
        self.btn_batal.clicked.connect(self.reject)

    def simpan_data(self):
        nama_toko = self.txt_nama_toko.text().strip()
        alamat = self.txt_alamat.text().strip()
        no_hp = self.txt_no_hp.text().strip()

        if not all([nama_toko, alamat, no_hp]):
            QtWidgets.QMessageBox.warning(
                self, "Peringatan", "Nama toko, alamat, dan no. HP wajib diisi!"
            )
            return

        try:
            toko = Toko(nama_toko=nama_toko, alamat=alamat, no_hp=no_hp)
        except ValueError as err:
            QtWidgets.QMessageBox.warning(self, "Peringatan", str(err))
            return
        sukses, pesan = toko.insert_data()
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.critical(self, "Gagal", pesan)


class Dialog_ubah_toko(QtWidgets.QDialog, UbahTokoUI):
    """Dialog untuk mengubah data toko yang dipilih."""

    def __init__(self, id_toko, nama_toko, alamat, no_hp, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.id_toko = int(id_toko)

        self.txt_nama_toko.setText(nama_toko)
        self.txt_alamat.setText(alamat)
        self.txt_no_hp.setText(no_hp)

        self.btn_simpan.clicked.connect(self.ubah_data)
        self.btn_batal.clicked.connect(self.reject)

    def ubah_data(self):
        nama_toko = self.txt_nama_toko.text().strip()
        alamat = self.txt_alamat.text().strip()
        no_hp = self.txt_no_hp.text().strip()

        if not all([nama_toko, alamat, no_hp]):
            QtWidgets.QMessageBox.warning(
                self, "Peringatan", "Nama toko, alamat, dan no. HP wajib diisi!"
            )
            return

        try:
            toko = Toko(
                id_toko=self.id_toko,
                nama_toko=nama_toko,
                alamat=alamat,
                no_hp=no_hp,
            )
        except ValueError as err:
            QtWidgets.QMessageBox.warning(self, "Peringatan", str(err))
            return
        sukses, pesan = toko.update_data()
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.critical(self, "Gagal", pesan)
