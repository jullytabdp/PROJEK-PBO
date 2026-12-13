"""Entry point aplikasi (mengikuti pola Main.py modul praktikum)."""

import sys
import traceback
from PyQt5 import QtWidgets

from controller.dashboard_admin import HalamanAdmin
from controller.dashboard_staf import HalamanStaf
from model.Pengguna import Pengguna
from ui import tema
from ui.form_login import Ui_MainWindow as LoginUI


def _penangan_error_global(exc_type, exc_value, exc_tb):
    pesan = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    print(pesan, file=sys.stderr)
    app = QtWidgets.QApplication.instance()
    if app is not None:
        QtWidgets.QMessageBox.critical(
            None,
            "Kesalahan Aplikasi",
            f"Terjadi kesalahan pada aplikasi:\n{exc_value}",
        )


class HalamanLogin(QtWidgets.QMainWindow, LoginUI):
    """Form login utama aplikasi."""

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.btn_keluar.clicked.connect(self.keluar)

    def keluar(self):
        QtWidgets.QApplication.quit()


class AppController:
    """Mengatur alur perpindahan halaman login dan dashboard sesuai role."""

    def __init__(self):
        sys.excepthook = _penangan_error_global
        tema.siapkan_dpi()  # harus sebelum QApplication dibuat
        self.app = QtWidgets.QApplication(sys.argv)
        tema.terapkan_tema(self.app)
        self.login = None
        self.window = None

    def logout(self):
        self.show_login()

    def run(self):
        self.show_login()
        sys.exit(self.app.exec_())

    def show_login(self):
        self.login = HalamanLogin()
        self.login.btn_login.clicked.connect(self.proses_login)
        self.login.txt_username.returnPressed.connect(self.proses_login)
        self.login.txt_password.returnPressed.connect(self.proses_login)
        self.login.show()
        self.login.txt_username.setFocus()

    def proses_login(self):
        try:
            username = self.login.txt_username.text().strip()
            password = self.login.txt_password.text()

            if not username or not password:
                QtWidgets.QMessageBox.warning(
                    self.login, "Error", "Isi username dan password!"
                )
                return

            pengguna, pesan = Pengguna.login(username, password)
            if not pengguna:
                QtWidgets.QMessageBox.warning(self.login, "Login Gagal", pesan)
                return

            if pengguna.is_admin():
                dashboard = HalamanAdmin(
                    current_user=pengguna, on_logout=self.logout
                )
            elif pengguna.get_role() == "StafGudang":
                dashboard = HalamanStaf(
                    current_user=pengguna, on_logout=self.logout
                )
            else:
                QtWidgets.QMessageBox.warning(
                    self.login,
                    "Role Tidak Dikenal",
                    f"Role '{pengguna.get_role()}' tidak memiliki akses.",
                )
                return

            self.window = dashboard
            if tema.DASHBOARD_PENUH:
                self.window.showMaximized()
            else:
                self.window.show()
            self.login.close()
        except Exception as err:
            traceback.print_exc()
            QtWidgets.QMessageBox.critical(
                self.login,
                "Kesalahan Login",
                f"Terjadi kesalahan saat membuka dashboard:\n{err}",
            )


if __name__ == "__main__":
    controller = AppController()
    controller.run()
