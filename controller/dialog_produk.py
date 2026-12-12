"""Controller dialog tambah dan ubah data produk hijab."""

from PyQt5 import QtWidgets
from model.Produk import Hijab
from model.Toko import Toko
from ui.tambah_produk import Ui_Dialog as TambahProdukUI
from ui.ubah_produk import Ui_Dialog as UbahProdukUI


def _isi_combo_toko(combo, id_toko_terpilih=None):
    """Mengisi combo toko (opsional) dan memilih toko yang sedang dipakai."""
    combo.clear()
    combo.addItem("(Tanpa toko)", None)
    for toko in Toko.select_data():
        combo.addItem(toko.get_nama_toko(), toko.get_id_toko())
    if id_toko_terpilih is not None:
        indeks = combo.findData(id_toko_terpilih)
        if indeks >= 0:
            combo.setCurrentIndex(indeks)



class Dialog_tambah_produk(QtWidgets.QDialog, TambahProdukUI):
    """Dialog untuk menambahkan produk hijab baru."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        _isi_combo_toko(self.cmb_toko_produk)
        self.btn_simpan.clicked.connect(self.simpan_data)
        self.btn_batal.clicked.connect(self.reject)

    def simpan_data(self):
        nama = self.txt_nama_produk.text().strip()
        jenis = self.cmb_jenis_produk.currentText().strip()
        warna = self.txt_warna.text().strip()
        bahan = self.txt_bahan.text().strip()
        stok = self.spin_stok.value()

        if not all([nama, jenis, warna, bahan]):
            QtWidgets.QMessageBox.warning(
                self, "Peringatan", "Nama produk, jenis, warna, dan bahan wajib diisi!"
            )
            return

        hijab = Hijab(
            nama_produk=nama,
            jenis_produk=jenis,
            warna=warna,
            bahan=bahan,
            stok=stok,
            id_toko=self.cmb_toko_produk.currentData(),
        )
        sukses, pesan = hijab.insert_data()
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.critical(self, "Gagal", pesan)


class Dialog_ubah_produk(QtWidgets.QDialog, UbahProdukUI):
    """Dialog untuk mengubah data produk hijab yang dipilih."""

    def __init__(
        self, id_produk, nama, jenis, warna, bahan, stok, id_toko=None, parent=None
    ):
        super().__init__(parent)
        self.setupUi(self)
        self.id_produk = int(id_produk)

        self.txt_nama_produk.setText(nama)
        self.cmb_jenis_produk.setCurrentText(jenis)
        self.txt_warna.setText(warna)
        self.txt_bahan.setText(bahan)
        self.spin_stok.setValue(int(stok))
        _isi_combo_toko(self.cmb_toko_produk, id_toko)

        self.btn_simpan.clicked.connect(self.ubah_data)
        self.btn_batal.clicked.connect(self.reject)

    def ubah_data(self):
        nama = self.txt_nama_produk.text().strip()
        jenis = self.cmb_jenis_produk.currentText().strip()
        warna = self.txt_warna.text().strip()
        bahan = self.txt_bahan.text().strip()
        stok = self.spin_stok.value()

        if not all([nama, jenis, warna, bahan]):
            QtWidgets.QMessageBox.warning(
                self, "Peringatan", "Nama produk, jenis, warna, dan bahan wajib diisi!"
            )
            return

        hijab = Hijab(
            id_produk=self.id_produk,
            nama_produk=nama,
            jenis_produk=jenis,
            warna=warna,
            bahan=bahan,
            stok=stok,
            id_toko=self.cmb_toko_produk.currentData(),
        )
        sukses, pesan = hijab.update_data()
        if sukses:
            QtWidgets.QMessageBox.information(self, "Sukses", pesan)
            self.accept()
        else:
            QtWidgets.QMessageBox.critical(self, "Gagal", pesan)
