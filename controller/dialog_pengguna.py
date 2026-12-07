"""Controller dialog tambah dan ubah data pengguna (khusus Admin)."""

from PyQt5 import QtWidgets
from model.Pengguna import Pengguna
from ui.tambah_pengguna import Ui_Dialog as TambahPenggunaUI
from ui.ubah_pengguna import Ui_Dialog as UbahPenggunaUI


class Dialog_tambah_pengguna(QtWidgets.QDialog, TambahPenggunaUI):
    """Dialog untuk menambah akun pengguna baru."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.btn_simpan.clicked.connect(self.simpan_data)
        self.btn_batal.clicked.connect(self.reject)

    def simpan_data(self):
        nama_lengkap = self.txt_nama_lengkap.text().strip()
        username = self.txt_username_pengguna.text().strip()
        password = self.txt_password_pengguna.text()
        role = self.cmb_role_pengguna.currentText()

        if not all([nama_lengkap, username, password]):
            QtWidgets.QMessageBox.warning(
                self,
                "Peringatan",
                "Nama lengkap, username, dan password wajib diisi!",
            )
            return

        pengguna = Pengguna(
            nama_lengkap=nama_lengkap,
            username=username,
            password=password,
            role=role,
        )
        sukses, pesan = pengguna.insert_data()
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Gagal", pesan)


class Dialog_ubah_pengguna(QtWidgets.QDialog, UbahPenggunaUI):
    """Dialog untuk mengubah data pengguna."""

    def __init__(self, id_pengguna, nama_lengkap, username, role, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.id_pengguna = int(id_pengguna)

        self.txt_nama_lengkap.setText(nama_lengkap)
        self.txt_username_pengguna.setText(username)
        idx_r = self.cmb_role_pengguna.findText(role)
        if idx_r >= 0:
            self.cmb_role_pengguna.setCurrentIndex(idx_r)

        self.btn_simpan.clicked.connect(self.ubah_data)
        self.btn_batal.clicked.connect(self.reject)

    def ubah_data(self):
        nama_lengkap = self.txt_nama_lengkap.text().strip()
        username = self.txt_username_pengguna.text().strip()
        password_baru = self.txt_password_pengguna.text()
        role = self.cmb_role_pengguna.currentText()

        if not nama_lengkap or not username:
            QtWidgets.QMessageBox.warning(
                self, "Peringatan", "Nama lengkap dan username wajib diisi!"
            )
            return

        pengguna = Pengguna(
            id_pengguna=self.id_pengguna,
            nama_lengkap=nama_lengkap,
            username=username,
            role=role,
        )
        sukses, pesan = pengguna.update_data(password_baru=password_baru or None)
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Gagal", pesan)
