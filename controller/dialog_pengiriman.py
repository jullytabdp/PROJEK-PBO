
"""Dialog tambah dan ubah pengiriman dengan banyak produk."""

from PyQt5 import QtCore, QtWidgets

from model.Pengiriman import Pengiriman
from model.Produk import Hijab
from model.Toko import Toko

from ui.tambah_pengiriman import Ui_Dialog as TambahPengirimanUI
from ui.ubah_pengiriman import Ui_Dialog as UbahPengirimanUI


class _BaseDialogPengiriman:

    def _isi_combo_relasi(self):
        try:
            self.daftar_produk = Hijab.select_all()
            daftar_toko = Toko.select_data()

        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self,
                'Kesalahan Database',
                f'Gagal memuat data produk/toko: {err}'
            )
            return

        self.cmb_produk_pengiriman.clear()
        self.info_produk = {}

        for produk in self.daftar_produk:
            self.cmb_produk_pengiriman.addItem(
                produk.info(),
                produk.get_id_produk()
            )

            self.info_produk[produk.get_id_produk()] = produk

        self.cmb_toko_pengiriman.clear()

        for toko in daftar_toko:
            self.cmb_toko_pengiriman.addItem(
                toko.get_nama_toko(),
                toko.get_id_toko()
            )

        self.cmb_produk_pengiriman.currentIndexChanged.connect(
            self._tampilkan_stok
        )

        self._tampilkan_stok()

    def _tampilkan_stok(self):
        id_produk = self.cmb_produk_pengiriman.currentData()
        produk = self.info_produk.get(id_produk)

        if produk:
            self.lbl_stok.setText(
                f'Stok tersedia: {produk.get_stok()}'
            )
        else:
            self.lbl_stok.setText('Stok tersedia: -')

    def _tambah_item(self):
        id_produk = self.cmb_produk_pengiriman.currentData()
        produk = self.info_produk.get(id_produk)

        if produk is None:
            return

        jumlah = self.spin_jumlah_pengiriman.value()

        # Jika produk sudah ada di tabel, tambahkan jumlahnya.
        for row in range(self.tbl_item.rowCount()):
            id_lama = int(
                self.tbl_item.item(row, 0).text()
            )

            if id_lama == int(id_produk):
                jumlah_lama = int(
                    self.tbl_item.item(row, 2).text()
                )

                jumlah_baru = jumlah_lama + jumlah

                if jumlah_baru > produk.get_stok():
                    QtWidgets.QMessageBox.warning(
                        self,
                        'Stok Tidak Cukup',
                        'Jumlah melebihi stok tersedia.'
                    )
                    return

                self.tbl_item.item(row, 2).setText(
                    str(jumlah_baru)
                )
                return

        if jumlah > produk.get_stok():
            QtWidgets.QMessageBox.warning(
                self,
                'Stok Tidak Cukup',
                'Jumlah melebihi stok tersedia.'
            )
            return

        row = self.tbl_item.rowCount()
        self.tbl_item.insertRow(row)

        data = [
            str(id_produk),
            produk.get_nama_produk(),
            str(jumlah),
            str(produk.get_stok())
        ]

        for col, nilai in enumerate(data):
            self.tbl_item.setItem(
                row,
                col,
                QtWidgets.QTableWidgetItem(nilai)
            )

    def _hapus_item(self):
        row = self.tbl_item.currentRow()

        if row >= 0:
            self.tbl_item.removeRow(row)

    def _ambil_items(self):
        items = []

        for row in range(self.tbl_item.rowCount()):
            items.append({
                'id_produk': int(
                    self.tbl_item.item(row, 0).text()
                ),
                'jumlah': int(
                    self.tbl_item.item(row, 2).text()
                )
            })

        return items

    def _hubungkan_tombol(self):
        self.btn_tambah_item.clicked.connect(
            self._tambah_item
        )

        self.btn_hapus_item.clicked.connect(
            self._hapus_item
        )

        self.btn_batal.clicked.connect(self.reject)


class Dialog_tambah_pengiriman(
    QtWidgets.QDialog,
    TambahPengirimanUI,
    _BaseDialogPengiriman
):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setupUi(self)
        self.setMinimumSize(700, 560)

        self.date_pengiriman.setDate(
            QtCore.QDate.currentDate()
        )

        self._isi_combo_relasi()
        self._hubungkan_tombol()

        self.btn_simpan.clicked.connect(
            self.simpan_data
        )

    def simpan_data(self):
        items = self._ambil_items()
        id_toko = self.cmb_toko_pengiriman.currentData()

        if not items or id_toko is None:
            QtWidgets.QMessageBox.warning(
                self,
                'Peringatan',
                'Pilih toko dan tambahkan minimal satu produk.'
            )
            return

        obj = Pengiriman(
            id_toko=id_toko,
            tanggal=self.date_pengiriman.date().toString(
                'yyyy-MM-dd'
            ),
            status=self.cmb_status_pengiriman.currentText(),
            items=items
        )

        berhasil, pesan = obj.insert_data()

        if berhasil:
            QtWidgets.QMessageBox.information(
                self,
                'Sukses',
                pesan
            )
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(
                self,
                'Gagal',
                pesan
            )


class Dialog_ubah_pengiriman(
    QtWidgets.QDialog,
    UbahPengirimanUI,
    _BaseDialogPengiriman
):

    def __init__(
        self,
        id_pengiriman,
        id_produk=None,
        id_toko=None,
        tanggal='',
        jumlah=0,
        status='Diproses',
        parent=None
    ):
        super().__init__(parent)

        self.setupUi(self)
        self.setMinimumSize(700, 560)

        self.id_pengiriman = int(id_pengiriman)

        self._isi_combo_relasi()
        self._hubungkan_tombol()

        # Pilih toko lama.
        if id_toko is not None:
            index = self.cmb_toko_pengiriman.findData(
                int(id_toko)
            )

            if index >= 0:
                self.cmb_toko_pengiriman.setCurrentIndex(index)

        # Isi tanggal lama.
        tanggal_obj = QtCore.QDate.fromString(
            str(tanggal)[:10],
            'yyyy-MM-dd'
        )

        if tanggal_obj.isValid():
            self.date_pengiriman.setDate(tanggal_obj)

        # Pilih status lama.
        index = self.cmb_status_pengiriman.findText(status)

        if index >= 0:
            self.cmb_status_pengiriman.setCurrentIndex(index)

        # Muat seluruh produk dalam pengiriman.
        try:
            daftar_detail = Pengiriman.select_detail(
                self.id_pengiriman
            )

            for item in daftar_detail:
                produk = self.info_produk.get(
                    item['id_produk']
                )

                if produk:
                    row = self.tbl_item.rowCount()
                    self.tbl_item.insertRow(row)

                    data = [
                        str(item['id_produk']),
                        produk.get_nama_produk(),
                        str(item['jumlah']),
                        str(produk.get_stok())
                    ]

                    for col, nilai in enumerate(data):
                        self.tbl_item.setItem(
                            row,
                            col,
                            QtWidgets.QTableWidgetItem(nilai)
                        )

        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self,
                'Database',
                f'Gagal memuat detail pengiriman: {err}'
            )

        self.btn_simpan.clicked.connect(
            self.ubah_data
        )

    def ubah_data(self):
        items = self._ambil_items()
        id_toko = self.cmb_toko_pengiriman.currentData()

        if not items or id_toko is None:
            QtWidgets.QMessageBox.warning(
                self,
                'Peringatan',
                'Pengiriman harus memiliki minimal satu produk.'
            )
            return

        obj = Pengiriman(
            id_pengiriman=self.id_pengiriman,
            id_toko=id_toko,
            tanggal=self.date_pengiriman.date().toString(
                'yyyy-MM-dd'
            ),
            status=self.cmb_status_pengiriman.currentText(),
            items=items
        )

        berhasil, pesan = obj.update_data()

        if berhasil:
            QtWidgets.QMessageBox.information(
                self,
                'Sukses',
                pesan
            )
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(
                self,
                'Gagal',
                pesan
            )


class Dialog_ubah_status_pengiriman(Dialog_ubah_pengiriman):
    """Dialog khusus Staf Gudang: hanya status yang boleh diubah."""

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

        sukses, pesan = Pengiriman.ubah_status(
            self.id_pengiriman,
            status
        )

        if sukses:
            QtWidgets.QMessageBox.information(
                self,
                "Sukses",
                pesan
            )
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(
                self,
                "Gagal",
                pesan
            )
