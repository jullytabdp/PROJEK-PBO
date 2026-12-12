"""Dialog untuk melihat detail satu pengiriman (info + daftar item produk).

File BARU: simpan di folder yang sama dengan file dialog/tab lain,
lalu import di tab Data Pengiriman:

    from detail_pengiriman_dialog import DetailPengirimanDialog
"""
from PyQt5.QtWidgets import (
    QAbstractItemView, QDialog, QFormLayout, QHeaderView, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout,
)


class DetailPengirimanDialog(QDialog):
    def __init__(self, pengiriman, items, parent=None):
        """
        pengiriman: dict -> {"id": ..., "toko": ..., "tanggal": ..., "status": ...}
        items: list of (nama_produk, jumlah)
        """
        super().__init__(parent)
        self.setWindowTitle(f"Detail Pengiriman #{pengiriman['id']}")
        self.resize(450, 400)

        layout = QVBoxLayout(self)

        info = QFormLayout()
        info.addRow("Toko Tujuan:", QLabel(str(pengiriman["toko"])))
        info.addRow("Tanggal:", QLabel(str(pengiriman["tanggal"])))
        info.addRow("Status:", QLabel(str(pengiriman["status"])))
        layout.addLayout(info)

        tabel = QTableWidget(len(items), 2)
        tabel.setHorizontalHeaderLabels(["Nama Produk", "Jumlah"])
        tabel.setEditTriggers(QAbstractItemView.NoEditTriggers)
        tabel.setSelectionBehavior(QAbstractItemView.SelectRows)
        tabel.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        tabel.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        for baris, (nama, jumlah) in enumerate(items):
            tabel.setItem(baris, 0, QTableWidgetItem(str(nama)))
            tabel.setItem(baris, 1, QTableWidgetItem(str(jumlah)))
        layout.addWidget(tabel)

        total = sum(int(jumlah) for _, jumlah in items)
        layout.addWidget(QLabel(f"Total jumlah: {total}"))

        tombol_tutup = QPushButton("Tutup")
        tombol_tutup.clicked.connect(self.accept)
        layout.addWidget(tombol_tutup)
