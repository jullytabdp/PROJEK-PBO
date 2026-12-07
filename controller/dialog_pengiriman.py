"""Controller dialog tambah dan ubah data pengiriman (berelasi dengan Produk & Toko)."""

from PyQt5 import QtCore, QtWidgets
from model.Pengiriman import Pengiriman
from model.Produk import Hijab
from model.Toko import Toko
from ui.tambah_pengiriman import Ui_Dialog as TambahPengirimanUI
from ui.ubah_pengiriman import Ui_Dialog as UbahPengirimanUI


class _BaseDialogPengiriman:
    """Helper pengisian QComboBox relasi produk dan toko untuk dialog pengiriman."""

    def _isi_combo_relasi(self):
        try:
            daftar_produk = Hijab.select_all()
            daftar_toko = Toko.select_data()
        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self, "Kesalahan Database", f"Gagal memuat data produk/toko: {err}"
            )
            return

        self.cmb_produk_pengiriman.clear()
        for hijab in daftar_produk:
            label = f"{hijab.get_nama_produk()} - {hijab.get_warna()} (Stok: {hijab.get_stok()})"
            self.cmb_produk_pengiriman.addItem(label, hijab.get_id_produk())

        self.cmb_toko_pengiriman.clear()
        for toko in daftar_toko:
            self.cmb_toko_pengiriman.addItem(
                toko.get_nama_toko(), toko.get_id_toko()
            )


class Dialog_tambah_pengiriman(
    QtWidgets.QDialog, TambahPengirimanUI, _BaseDialogPengiriman
):
    """Dialog untuk menambah pengiriman baru dengan pengecekan & pengurangan stok."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.date_pengiriman.setDate(QtCore.QDate.currentDate())
        self._isi_combo_relasi()

        self.btn_simpan.clicked.connect(self.simpan_data)
        self.btn_batal.clicked.connect(self.reject)

    def simpan_data(self):
        id_produk = self.cmb_produk_pengiriman.currentData()
        id_toko = self.cmb_toko_pengiriman.currentData()
        tanggal = self.date_pengiriman.date().toString("yyyy-MM-dd")
        jumlah = self.spin_jumlah_pengiriman.value()
        status = self.cmb_status_pengiriman.currentText()

        if id_produk is None or id_toko is None:
            QtWidgets.QMessageBox.warning(
                self, "Peringatan", "Produk dan toko tujuan harus tersedia!"
            )
            return

        pengiriman = Pengiriman(
            id_produk=id_produk,
            id_toko=id_toko,
            tanggal=tanggal,
            jumlah=jumlah,
            status=status,
        )
        sukses, pesan = pengiriman.insert_data()
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Gagal", pesan)


class Dialog_ubah_pengiriman(
    QtWidgets.QDialog, UbahPengirimanUI, _BaseDialogPengiriman
):
    """Dialog untuk mengubah data pengiriman dan menyesuaikan stok secara aman."""

    def __init__(
        self,
        id_pengiriman,
        id_produk,
        id_toko,
        tanggal,
        jumlah,
        status,
        parent=None,
    ):
        super().__init__(parent)
        self.setupUi(self)
        self.id_pengiriman = int(id_pengiriman)
        self._isi_combo_relasi()

        idx_p = self.cmb_produk_pengiriman.findData(int(id_produk))
        if idx_p >= 0:
            self.cmb_produk_pengiriman.setCurrentIndex(idx_p)

        idx_t = self.cmb_toko_pengiriman.findData(int(id_toko))
        if idx_t >= 0:
            self.cmb_toko_pengiriman.setCurrentIndex(idx_t)

        tgl = QtCore.QDate.fromString(str(tanggal), "yyyy-MM-dd")
        if tgl.isValid():
            self.date_pengiriman.setDate(tgl)

        self.spin_jumlah_pengiriman.setValue(int(jumlah))
        idx_s = self.cmb_status_pengiriman.findText(status)
        if idx_s >= 0:
            self.cmb_status_pengiriman.setCurrentIndex(idx_s)

        self.btn_simpan.clicked.connect(self.ubah_data)
        self.btn_batal.clicked.connect(self.reject)

    def ubah_data(self):
        id_produk = self.cmb_produk_pengiriman.currentData()
        id_toko = self.cmb_toko_pengiriman.currentData()
        tanggal = self.date_pengiriman.date().toString("yyyy-MM-dd")
        jumlah = self.spin_jumlah_pengiriman.value()
        status = self.cmb_status_pengiriman.currentText()

        if id_produk is None or id_toko is None:
            QtWidgets.QMessageBox.warning(
                self, "Peringatan", "Produk dan toko tujuan harus tersedia!"
            )
            return

        pengiriman = Pengiriman(
            id_pengiriman=self.id_pengiriman,
            id_produk=id_produk,
            id_toko=id_toko,
            tanggal=tanggal,
            jumlah=jumlah,
            status=status,
        )
        sukses, pesan = pengiriman.update_data()
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Gagal", pesan)


class Dialog_ubah_status_pengiriman(Dialog_ubah_pengiriman):
    """Dialog khusus Staf Gudang: hanya status yang boleh diubah.

    Memakai ulang form ubah pengiriman, tetapi produk, toko, tanggal, dan
    jumlah dikunci. Penyimpanan memanggil Pengiriman.ubah_status().
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setWindowTitle("Ubah Status Pengiriman")
        for widget in (
            self.cmb_produk_pengiriman,
            self.cmb_toko_pengiriman,
            self.date_pengiriman,
            self.spin_jumlah_pengiriman,
        ):
            widget.setEnabled(False)

    def ubah_data(self):
        status = self.cmb_status_pengiriman.currentText()
        sukses, pesan = Pengiriman.ubah_status(self.id_pengiriman, status)
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Gagal", pesan)
