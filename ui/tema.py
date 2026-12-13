# -*- coding: utf-8 -*-
"""Tema tampilan terpusat untuk aplikasi Gudang dan Distribusi Hijab.

Semua urusan warna, ukuran huruf, ikon, dan ukuran jendela ada di SATU file
ini, jadi file hasil pyuic5 di folder ui/ tidak perlu diubah-ubah.

Cara kerja singkat:
  1. Main.py memanggil  tema.siapkan_dpi()  sebelum QApplication dibuat,
     lalu  tema.terapkan_tema(app)  sesudahnya.
  2. Setiap kali jendela (login, dashboard, dialog) tampil, fungsi
     hias()  otomatis dipanggil: gaya lama dari file .ui dihapus, ikon
     dipasang di tombol/tab, tabel dirapikan, dan ukuran jendela diatur.

Ingin ganti warna?  Ubah satu baris saja:  PALET_AKTIF = "teal"
(pilihan: "lavender", "ungu", "kopi", "lotus", "teal", "navy", "zamrud").
"""

import os
import tempfile
from string import Template

from PyQt5 import QtCore, QtGui, QtWidgets

try:  # QtSvg ikut terpasang bersama PyQt5; kalau tidak ada, ikon dilewati.
    from PyQt5.QtSvg import QSvgRenderer
except ImportError:  # pragma: no cover
    QSvgRenderer = None


# ======================================================================
# PENGATURAN YANG BOLEH KAMU UBAH
# ======================================================================

PALET_AKTIF = "lavender"      # "lavender" | "ungu" | "kopi" | "lotus" | "teal" | "navy" | "zamrud"
DASHBOARD_PENUH = True        # True = dashboard terbuka memenuhi layar
MODE_UKURAN = "otomatis"      # "otomatis" | "normal" | "sedang" | "kompak"
                              # otomatis = ikut tinggi layar (layar kecil -> lebih padat)
UKURAN_LOGIN = (560, 660)     # ukuran maksimal jendela login (otomatis dipangkas sesuai layar)
UKURAN_DASHBOARD = (1280, 780)  # dipakai kalau DASHBOARD_PENUH = False
LEBAR_MIN_DIALOG = 520        # lebar form tambah/ubah
UKURAN_DIALOG_PENGIRIMAN = (820, 600)  # form pengiriman (dipangkas sesuai layar)


# ======================================================================
# PALET WARNA
# ======================================================================
# ink          : header & judul (paling gelap)
# utama        : tombol utama, tab aktif, fokus input
# utama_gelap  : tombol utama saat disorot mouse
# latar        : warna latar jendela
# garis        : garis tipis (kartu, tabel)
# garis_kuat   : garis kotak input
# teks / redup : teks biasa / teks pendukung
# sorot        : warna baris tabel yang dipilih
# bahaya       : tombol hapus & logout
# Semua pasangan teks-putih di atas "utama" dan "bahaya" lolos kontras WCAG AA.

PALET = {
    "teal": {
        "garis_tabel": "@garis_kuat",
        "aksen": "@utama", "header_teks": "#D3E3EE", "header_tabel": "#E9EFF5", "baris_alt": "#F6F9FB", "scroll": "#BAC7D3", "scroll_hover": "#8FA2B5", "nonaktif": "#C9D3DD",
        "ink": "#123043", "utama": "#1F6F8B", "utama_gelap": "#175870",
        "latar": "#F1F5F8", "garis": "#D5DEE7", "garis_kuat": "#B3C1CF",
        "teks": "#1C2B39", "redup": "#5B6B7C", "sorot": "#D6EAF1",
        "hover_netral": "#E7EEF4", "bahaya": "#C0392B",
        "bahaya_gelap": "#A02F23",
    },
    "navy": {
        "garis_tabel": "@garis_kuat",
        "aksen": "@utama", "header_teks": "#D3E3EE", "header_tabel": "#E9EFF5", "baris_alt": "#F6F9FB", "scroll": "#BAC7D3", "scroll_hover": "#8FA2B5", "nonaktif": "#C9D3DD",
        "ink": "#16324F", "utama": "#2F6690", "utama_gelap": "#245073",
        "latar": "#F3F5F8", "garis": "#D5DDE5", "garis_kuat": "#B5C2D0",
        "teks": "#1D2A38", "redup": "#5E6D7D", "sorot": "#DAE8F4",
        "hover_netral": "#E8EEF4", "bahaya": "#C0392B",
        "bahaya_gelap": "#A02F23",
    },
    "zamrud": {
        "garis_tabel": "@garis_kuat",
        "aksen": "@utama", "header_teks": "#D3E3EE", "header_tabel": "#E9EFF5", "baris_alt": "#F6F9FB", "scroll": "#BAC7D3", "scroll_hover": "#8FA2B5", "nonaktif": "#C9D3DD",
        "ink": "#12352B", "utama": "#1F7A5C", "utama_gelap": "#186049",
        "latar": "#F2F6F4", "garis": "#D4E0DA", "garis_kuat": "#B2C5BC",
        "teks": "#1B2D26", "redup": "#5A6E65", "sorot": "#D6EEE3",
        "hover_netral": "#E6EFEA", "bahaya": "#C0392B",
        "bahaya_gelap": "#A02F23",
    },
    "lotus": {
        "garis_tabel": "@garis_kuat",
        "ink": "#0A3323", "utama": "#105666", "utama_gelap": "#0B4150",
        "latar": "#F7F4D5", "garis": "#DAD9B4", "garis_kuat": "#839958",
        "teks": "#14281F", "redup": "#5E6B4F", "sorot": "#DDE5BF",
        "hover_netral": "#ECE9C5", "bahaya": "#B04A3F",
        "bahaya_gelap": "#8F3A31",
        "aksen": "#D3968C", "header_teks": "#E4E6C4",
        "header_tabel": "#E9EBC9", "baris_alt": "#FBFAEA",
        "scroll": "#C3C79C", "scroll_hover": "#839958",
        "nonaktif": "#D5D7BC",
    },
    "kopi": {
        "garis_tabel": "@garis_kuat",
        # Dari Pantone: Transparent Yellow, Sceptre Red, Cerulean Blue,
        # Potting Soil, Java Brown.
        "ink": "#4D0E12", "utama": "#4A2E27", "utama_gelap": "#231815",
        "latar": "#F5EFC6", "garis": "#C9D6E6", "garis_kuat": "#7C94B3",
        "teks": "#231815", "redup": "#6B5750", "sorot": "#CBD9EA",
        "hover_netral": "#EAE3B8", "bahaya": "#B3261E",
        "bahaya_gelap": "#8E1D17",
        "aksen": "#A5BCD6", "header_teks": "#F5EFC6",
        "header_tabel": "#E4EAF2", "baris_alt": "#FAF8EA",
        "scroll": "#CFC5A0", "scroll_hover": "#8B7469",
        "nonaktif": "#D8D2B4",
    },
    "ungu": {
        "garis_tabel": "@garis_kuat",
        # Dari gambar: Honeydew, Vanilla Custard, Periwinkle, Amethyst,
        # Dark Ultramarine.
        "ink": "#290087", "utama": "#A230A4", "utama_gelap": "#7F2481",
        "latar": "#F6FFE9", "garis": "#CAC5E5", "garis_kuat": "#8C85BD",
        "teks": "#1B0F3A", "redup": "#5B5380", "sorot": "#DDD9F0",
        "hover_netral": "#E6E2F4", "bahaya": "#C62828",
        "bahaya_gelap": "#9E1F1F",
        "aksen": "#F7E0A4", "header_teks": "#F7E0A4",
        "header_tabel": "#E7E4F4", "baris_alt": "#F8F6FC",
        "scroll": "#C9C3E3", "scroll_hover": "#8C85BD",
        "nonaktif": "#D9D5EA",
    },
    "lavender": {
        "garis_tabel": "#B9A8D6",
        # Dari gambar: DBC9F9, BC7EBF, 8E68A9, 312048, 203B6F, 384F95, A6BAEE.
        "ink": "#312048", "utama": "#384F95", "utama_gelap": "#203B6F",
        "latar": "#F4EEFC", "garis": "#DBC9F9", "garis_kuat": "#8E68A9",
        "teks": "#231635", "redup": "#5A4A73", "sorot": "#E6DAFA",
        "hover_netral": "#EADFFB", "bahaya": "#B3261E",
        "bahaya_gelap": "#8E1D17",
        "aksen": "#BC7EBF", "header_teks": "#DBC9F9",
        "header_tabel": "#EBE1FB", "baris_alt": "#F9F5FE",
        "scroll": "#D2C0F0", "scroll_hover": "#8E68A9",
        "nonaktif": "#DDD3EE",
    },
}

# Warna status pengiriman (tetap sama di semua palet supaya maknanya konsisten)
WARNA_STATUS = {
    "Diproses": "#B45309",   # oranye tua  -> masih menunggu
    "Dikirim": "#0B6E99",    # biru        -> dalam perjalanan
    "Selesai": "#15803D",    # hijau       -> beres
}


# ======================================================================
# IKON (SVG gaya garis, digambar ulang dengan warna sesuai kebutuhan)
# ======================================================================

_IKON_SVG = {
    "masuk": '<path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/>'
             '<polyline points="10 17 15 12 10 7"/>'
             '<line x1="15" y1="12" x2="3" y2="12"/>',
    "keluar": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>'
              '<polyline points="16 17 21 12 16 7"/>'
              '<line x1="21" y1="12" x2="9" y2="12"/>',
    "cari": '<circle cx="11" cy="11" r="7"/>'
            '<line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    "ulang": '<polyline points="1 4 1 10 7 10"/>'
             '<path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>',
    "segarkan": '<polyline points="23 4 23 10 17 10"/>'
                '<path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>',
    "tambah": '<line x1="12" y1="5" x2="12" y2="19"/>'
              '<line x1="5" y1="12" x2="19" y2="12"/>',
    "pensil": '<path d="M12 20h9"/>'
              '<path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>',
    "sampah": '<polyline points="3 6 5 6 21 6"/>'
              '<path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>'
              '<path d="M10 11v6"/><path d="M14 11v6"/>'
              '<path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>',
    "mata": '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>'
            '<circle cx="12" cy="12" r="3"/>',
    "centang": '<polyline points="20 6 9 17 4 12"/>',
    "silang": '<line x1="18" y1="6" x2="6" y2="18"/>'
              '<line x1="6" y1="6" x2="18" y2="18"/>',
    "kotak": '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8'
             'a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>'
             '<polyline points="3.27 6.96 12 12.01 20.73 6.96"/>'
             '<line x1="12" y1="22.08" x2="12" y2="12"/>',
    "toko": '<path d="M3 9l1.5-5h15L21 9"/>'
            '<path d="M3 9a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0"/>'
            '<path d="M5 12v8h14v-8"/><path d="M10 20v-5h4v5"/>',
    "truk": '<rect x="1" y="4" width="14" height="12" rx="1"/>'
            '<polygon points="15 8 19 8 23 12 23 16 15 16 15 8"/>'
            '<circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/>',
    "pengguna": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>'
                '<circle cx="9" cy="7" r="4"/>'
                '<path d="M23 21v-2a4 4 0 0 0-3-3.87"/>'
                '<path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "orang": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>'
             '<circle cx="12" cy="7" r="4"/>',
    "bawah": '<polyline points="6 9 12 15 18 9"/>',
    "atas": '<polyline points="18 15 12 9 6 15"/>',
    "gembok": '<rect x="3" y="11" width="18" height="11" rx="2"/>'
              '<path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
}

_BUNGKUS_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="{warna}" stroke-width="2" stroke-linecap="round" '
    'stroke-linejoin="round">{isi}</svg>'
)


def _pixmap_ikon(nama, warna, ukuran=64):
    pm = QtGui.QPixmap(ukuran, ukuran)
    pm.fill(QtCore.Qt.transparent)
    if QSvgRenderer is None or nama not in _IKON_SVG:
        return pm
    svg = _BUNGKUS_SVG.format(warna=warna, isi=_IKON_SVG[nama])
    renderer = QSvgRenderer(QtCore.QByteArray(svg.encode("utf-8")))
    painter = QtGui.QPainter(pm)
    painter.setRenderHint(QtGui.QPainter.Antialiasing)
    renderer.render(painter)
    painter.end()
    return pm


def ikon(nama, warna="#FFFFFF", ukuran=64):
    """Buat QIcon dari nama ikon (lihat kamus _IKON_SVG)."""
    return QtGui.QIcon(_pixmap_ikon(nama, warna, ukuran))


def _ikon_titik(warna, ukuran=20):
    """Titik berwarna kecil untuk penanda status di tabel."""
    pm = QtGui.QPixmap(ukuran, ukuran)
    pm.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(pm)
    painter.setRenderHint(QtGui.QPainter.Antialiasing)
    painter.setPen(QtCore.Qt.NoPen)
    painter.setBrush(QtGui.QColor(warna))
    margin = ukuran * 0.28
    painter.drawEllipse(QtCore.QRectF(margin, margin,
                                      ukuran - 2 * margin, ukuran - 2 * margin))
    painter.end()
    return QtGui.QIcon(pm)


def beri_warna_status(item):
    """Beri warna + titik pada sel status pengiriman (teks tidak diubah)."""
    warna = WARNA_STATUS.get(item.text())
    if not warna:
        return
    item.setForeground(QtGui.QBrush(QtGui.QColor(warna)))
    font = item.font()
    font.setBold(True)
    item.setFont(font)
    item.setIcon(_ikon_titik(warna))


# ======================================================================
# STYLESHEET GLOBAL
# ======================================================================

_GAYA = Template(r"""
QWidget {
    font-family: "Segoe UI", "Noto Sans", "Helvetica Neue", Arial, sans-serif;
    font-size: ${fs}pt;
    color: $teks;
}
QMainWindow, QDialog { background-color: $latar; }
QToolTip {
    background-color: $ink; color: #FFFFFF; border: none; padding: 6px 8px;
}
QStatusBar { background: transparent; color: $redup; }

/* ---------- Header dashboard ---------- */
QFrame#frm_header { background-color: $ink; border-radius: 10px; }
QLabel#lbl_app_title { color: #FFFFFF; font-size: ${fs_judul}pt; font-weight: 700; }
QLabel#lbl_user_info { color: $header_teks; font-size: ${fs}pt; font-weight: 600; }
QLabel#logo_header { background-color: rgba(255,255,255,36); border-radius: 10px; }

/* ---------- Kartu login ---------- */
QFrame#frm_login {
    background-color: #FFFFFF; border: 1px solid $garis; border-radius: 14px;
}
QLabel#logo_login { background-color: $utama; border-radius: 16px; }
QLabel#lbl_title { color: $ink; font-size: ${fs_login}pt; font-weight: 700; }
QLabel#lbl_subtitle { color: $utama; font-size: ${fs_sub}pt; font-weight: 600; }
QLabel#lbl_username, QLabel#lbl_password { color: $ink; font-weight: 600; }
QLabel#lbl_info { color: $redup; font-size: ${fs_kecil}pt; }

/* ---------- Tombol ---------- */
QPushButton {
    background-color: $utama; color: #FFFFFF;
    border: 1px solid $utama; border-radius: 6px;
    padding: 0px ${pad_btn_x}px; min-height: ${h_btn}px;
    font-weight: 600;
}
QPushButton:hover { background-color: $utama_gelap; border-color: $utama_gelap; }
QPushButton:pressed { background-color: $ink; border-color: $ink; }
QPushButton:disabled { background-color: $nonaktif; border-color: $nonaktif; color: #F4F7FA; }

QPushButton[variant="bahaya"] { background-color: $bahaya; border-color: $bahaya; }
QPushButton[variant="bahaya"]:hover { background-color: $bahaya_gelap; border-color: $bahaya_gelap; }

QPushButton[variant="netral"] {
    background-color: #FFFFFF; color: $ink; border: 1px solid $garis_kuat;
}
QPushButton[variant="netral"]:hover { background-color: $hover_netral; border-color: $redup; }
QPushButton[variant="netral"]:pressed { background-color: $garis; }

/* ---------- Kotak isian ---------- */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {
    background-color: #FFFFFF; color: $teks;
    border: 1px solid $garis_kuat; border-radius: 6px;
    padding: 4px 10px; min-height: ${h_input}px;
    selection-background-color: $utama; selection-color: #FFFFFF;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
QDoubleSpinBox:focus, QDateEdit:focus {
    border: 2px solid $utama; padding: 3px 9px;
}
QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled,
QDoubleSpinBox:disabled, QDateEdit:disabled {
    background-color: $latar; color: $redup;
}
/* kotak isian di dalam combo/spin jangan diberi bingkai ganda */
QComboBox QLineEdit, QAbstractSpinBox QLineEdit {
    border: none; padding: 0px; min-height: 0px; background: transparent;
}
QComboBox QAbstractItemView {
    background-color: #FFFFFF; border: 1px solid $garis_kuat; outline: 0;
    selection-background-color: $sorot; selection-color: $ink;
}

/* ---------- Tanda panah combo, tanggal, dan kotak angka ---------- */
QSpinBox::up-button, QDoubleSpinBox::up-button, QDateEdit::up-button {
    subcontrol-origin: border; subcontrol-position: top right;
    width: 24px; border: none; background: transparent;
}
QSpinBox::down-button, QDoubleSpinBox::down-button, QDateEdit::down-button {
    subcontrol-origin: border; subcontrol-position: bottom right;
    width: 24px; border: none; background: transparent;
}
QComboBox::drop-down, QDateEdit::drop-down {
    subcontrol-origin: padding; subcontrol-position: center right;
    width: 28px; border: none; background: transparent;
}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow, QDateEdit::up-arrow {
    image: url("$img_atas"); width: 12px; height: 12px;
}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow,
QDateEdit::down-arrow, QComboBox::down-arrow {
    image: url("$img_bawah"); width: 12px; height: 12px;
}

/* ---------- Tab ---------- */
QTabWidget::pane {
    border: 1px solid $garis; border-radius: 8px;
    border-top-left-radius: 0px;
    background-color: #FFFFFF; top: -1px;
}
QTabBar::tab {
    background-color: transparent; color: $redup;
    padding: ${pad_tab_v}px ${pad_tab_h}px; margin-right: 4px; min-height: ${h_tab}px;
    border: 1px solid transparent; border-top: 3px solid transparent;
    border-bottom: none;
    border-top-left-radius: 8px; border-top-right-radius: 8px;
    font-weight: 600;
}
QTabBar::tab:hover:!selected { background-color: $hover_netral; color: $ink; }
QTabBar::tab:selected {
    background-color: #FFFFFF; color: $utama_gelap;
    border: 1px solid $garis; border-top: 3px solid $aksen; border-bottom: none;
}

/* ---------- Tabel ---------- */
QTableWidget, QTableView {
    background-color: #FFFFFF;
    border: 1px solid $garis_tabel; border-radius: 0px;
    gridline-color: $garis_tabel; outline: 0;
    selection-background-color: #FFFFFF; selection-color: $ink;
}
QTableWidget::item { padding: 4px 10px; }
/* baris terpilih tetap putih; ditandai garis tebal di atas & bawahnya */
QTableWidget::item:selected {
    background-color: #FFFFFF; color: $ink;
    border-top: 2px solid $utama; border-bottom: 2px solid $utama;
}
QHeaderView { background-color: $header_tabel; }
QHeaderView::section {
    background-color: $header_tabel; color: $ink;
    padding: ${pad_head}px 10px; border: none;
    border-right: 1px solid $garis_tabel;
    border-bottom: 2px solid $garis_kuat;
    font-weight: 700;
}
QTableCornerButton::section { background-color: $header_tabel; border: none; }

/* ---------- Scrollbar ---------- */
QScrollBar:vertical { background: transparent; width: 14px; margin: 0px; }
QScrollBar::handle:vertical {
    background: $scroll; border-radius: 5px; min-height: 36px; margin: 2px;
}
QScrollBar::handle:vertical:hover { background: $scroll_hover; }
QScrollBar:horizontal { background: transparent; height: 14px; margin: 0px; }
QScrollBar::handle:horizontal {
    background: $scroll; border-radius: 5px; min-width: 36px; margin: 2px;
}
QScrollBar::handle:horizontal:hover { background: $scroll_hover; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0px; height: 0px; }
QScrollBar::add-page, QScrollBar::sub-page { background: none; }

/* ---------- Kotak pesan ---------- */
QMessageBox { background-color: #FFFFFF; }
QMessageBox QPushButton { min-width: 96px; }
""")


def _palet():
    """Palet aktif; nilai "@nama" artinya "samakan dengan warna nama"."""
    p = dict(PALET[PALET_AKTIF])
    for kunci, nilai in list(p.items()):
        if nilai.startswith("@"):
            p[kunci] = p[nilai[1:]]
    return p


# Ukuran per "mode". Mode dipilih otomatis dari tinggi layar (dalam piksel
# logis, sudah memperhitungkan skala Windows) supaya layar kecil tetap muat.
#   f        : faktor pengecil untuk ukuran lain (logo, margin, ikon)
#   fs       : ukuran huruf dasar (pt)
#   h_*      : tinggi isi tombol / kotak isian / tab (di luar padding)
_UKURAN_MODE = {
    "normal": dict(f=1.00, fs=11, h_btn=40, h_input=30, h_tab=24, h_baris=44,
                   h_judul=46, pad_tab_v=10, pad_tab_h=22, pad_btn_x=18,
                   pad_head=8, jarak=14),
    "sedang": dict(f=0.88, fs=10, h_btn=36, h_input=26, h_tab=20, h_baris=38,
                   h_judul=40, pad_tab_v=8, pad_tab_h=18, pad_btn_x=16,
                   pad_head=6, jarak=12),
    "kompak": dict(f=0.78, fs=9, h_btn=32, h_input=22, h_tab=18, h_baris=34,
                   h_judul=36, pad_tab_v=6, pad_tab_h=16, pad_btn_x=14,
                   pad_head=4, jarak=8),
}


def _layar():
    return QtWidgets.QApplication.primaryScreen().availableGeometry()


def _skala():
    mode = MODE_UKURAN
    if mode not in _UKURAN_MODE:
        tinggi = _layar().height()
        mode = "normal" if tinggi >= 800 else ("sedang" if tinggi >= 640 else "kompak")
    return _UKURAN_MODE[mode]


def _gambar_panah():
    """Tulis ikon panah ke folder sementara agar bisa dipakai stylesheet."""
    folder = os.path.join(tempfile.gettempdir(), "gudang_hijab_tema")
    hasil = {}
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        pass
    for nama, kunci in (("bawah", "img_bawah"), ("atas", "img_atas")):
        path = os.path.join(folder, f"panah_{nama}_{PALET_AKTIF}.png")
        try:
            _pixmap_ikon(nama, _palet()["ink"], 48).save(path, "PNG")
        except Exception:
            pass
        hasil[kunci] = path.replace("\\", "/")
    return hasil


def _buat_gaya():
    s = _skala()
    nilai = _palet()
    nilai.update(s)
    nilai.update(fs_judul=s["fs"] + 5, fs_login=s["fs"] + 8,
                 fs_sub=s["fs"] + 2, fs_kecil=s["fs"] - 1)
    nilai.update(_gambar_panah())
    return _GAYA.substitute(nilai)


# ======================================================================
# PENERAPAN KE APLIKASI
# ======================================================================

def siapkan_dpi():
    """Panggil SEBELUM QApplication dibuat, supaya tampilan tajam dan
    ukurannya ikut skala layar Windows (125%, 150%, dst)."""
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps, True)


def terapkan_tema(app):
    """Pasang gaya global, font dasar, ikon aplikasi, dan penghias otomatis."""
    app.setStyle("Fusion")
    app.setFont(QtGui.QFont("Segoe UI", _skala()["fs"]))
    app.setStyleSheet(_buat_gaya())
    app.setWindowIcon(ikon("kotak", _palet()["utama"]))
    # Simpan di app supaya tidak dihapus oleh garbage collector.
    app._penghias_tema = _PenghiasOtomatis(app)
    app.installEventFilter(app._penghias_tema)


class _PenghiasOtomatis(QtCore.QObject):
    """Memanggil hias() satu kali pada setiap jendela yang baru tampil."""

    def eventFilter(self, obj, event):
        if (event.type() == QtCore.QEvent.Show
                and isinstance(obj, (QtWidgets.QMainWindow, QtWidgets.QDialog))
                and not isinstance(obj, QtWidgets.QMessageBox)
                and not obj.property("_sudah_dihias")):
            obj.setProperty("_sudah_dihias", True)
            try:
                hias(obj)
            except Exception as err:  # tampilan gagal jangan sampai merusak aplikasi
                print(f"[tema] gagal menghias {type(obj).__name__}: {err}")
        return False


# ======================================================================
# PENGHIAS PER JENDELA
# ======================================================================

QWIDGETSIZE_MAX = 16777215


def hias(jendela):
    """Rapikan satu jendela: hapus gaya lama, pasang ikon, atur ukuran."""
    _hapus_gaya_lama(jendela)
    _longgarkan_ukuran(jendela)
    di_dialog = isinstance(jendela, QtWidgets.QDialog)

    for tombol in jendela.findChildren(QtWidgets.QPushButton):
        _hias_tombol(tombol)
    for tabel in jendela.findChildren(QtWidgets.QTableWidget):
        _hias_tabel(tabel, di_dialog)
    for angka in jendela.findChildren(QtWidgets.QAbstractSpinBox):
        angka.setMinimumWidth(int(90 * _skala()["f"]))

    if hasattr(jendela, "frm_login"):
        _hias_login(jendela)
    elif hasattr(jendela, "tab_widget"):
        _hias_dashboard(jendela)
    elif di_dialog:
        _hias_dialog(jendela)


def _hapus_gaya_lama(jendela):
    """Gaya bawaan dari file .ui (warna lama) dibuang, diganti gaya global."""
    for w in [jendela] + jendela.findChildren(QtWidgets.QWidget):
        if w.styleSheet():
            w.setStyleSheet("")


def _longgarkan_ukuran(jendela):
    """Ukuran kaku dari file .ui (tombol 220x45, kotak angka 75x40, dst.)
    dilepas. Ukuran kini ditentukan gaya + ukuran huruf, jadi tidak ada
    teks terpotong dan jendela tidak melebihi layar."""
    for w in jendela.findChildren(QtWidgets.QWidget):
        if isinstance(w, (QtWidgets.QPushButton, QtWidgets.QLineEdit,
                          QtWidgets.QComboBox, QtWidgets.QAbstractSpinBox)):
            w.setMinimumSize(0, 0)
            w.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)
        elif isinstance(w, QtWidgets.QLabel):
            w.setMinimumSize(0, 0)


# ---------------------------- tombol ----------------------------------

def _tentukan_tombol(tombol):
    """Kembalikan (nama_ikon, varian) berdasarkan nama/teks tombol."""
    nama, teks = tombol.objectName(), tombol.text().strip()

    if nama == "btn_logout":
        return "keluar", "bahaya"
    if nama.startswith("btn_hapus"):
        return "sampah", "bahaya"
    if nama.startswith("btn_tambah"):
        return "tambah", "utama"
    if nama.startswith("btn_ubah"):
        return ("segarkan" if "Status" in teks else "pensil"), "utama"
    if nama == "btn_lihat_pengiriman" or teks == "Lihat Detail":
        return "mata", "utama"
    if nama == "btn_cari_produk":
        return "cari", "utama"
    if nama == "btn_reset_cari_produk":
        return "ulang", "netral"
    if nama == "btn_simpan":
        return "centang", "utama"
    if nama == "btn_login":
        return "masuk", "utama"
    if nama in ("btn_batal", "btn_keluar") or teks in ("Batal", "Keluar", "Tutup"):
        return "silang", "netral"
    return None, "utama"


def _hias_tombol(tombol):
    s = _skala()
    nama_ikon, varian = _tentukan_tombol(tombol)
    tombol.setProperty("variant", varian)
    # Muat ulang gaya supaya properti "variant" langsung terbaca.
    tombol.style().unpolish(tombol)
    tombol.style().polish(tombol)
    tombol.setMinimumHeight(s["h_btn"] + 4)
    tombol.setCursor(QtCore.Qt.PointingHandCursor)
    if nama_ikon:
        warna = "#FFFFFF" if varian in ("utama", "bahaya") else _palet()["ink"]
        tombol.setIcon(ikon(nama_ikon, warna))
        ukuran = int(20 * s["f"])
        tombol.setIconSize(QtCore.QSize(ukuran, ukuran))


# ----------------------------- tabel ----------------------------------

def _hias_tabel(tabel, di_dialog=False):
    s = _skala()
    tabel.setShowGrid(True)             # garis antar sel terlihat
    tabel.setAlternatingRowColors(False)  # satu warna saja
    tabel.verticalHeader().setDefaultSectionSize(s["h_baris"])
    tabel.horizontalHeader().setMinimumHeight(s["h_judul"])
    tabel.horizontalHeader().setHighlightSections(False)
    if di_dialog:
        tabel.verticalHeader().setVisible(False)   # nomor baris tidak perlu
        tabel.setMinimumHeight(int(110 * s["f"]))
        _atur_kolom_dialog(tabel)


def _atur_kolom_dialog(tabel):
    """Kolom "Nama"/"Daftar" melebar mengisi sisa ruang, kolom lain pas isi."""
    header = tabel.horizontalHeader()
    jumlah = tabel.columnCount()
    if jumlah == 0:
        return
    lebar = jumlah - 1
    for i in range(jumlah):
        item = tabel.horizontalHeaderItem(i)
        teks = item.text() if item is not None else ""
        if "Nama" in teks or "Daftar" in teks:
            lebar = i
    header.setStretchLastSection(False)
    for i in range(jumlah):
        mode = (QtWidgets.QHeaderView.Stretch if i == lebar
                else QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(i, mode)


# ---------------------------- helper ----------------------------------

def _label_ikon(nama_ikon, warna, ukuran_ikon, ukuran_kotak, nama_objek=None):
    label = QtWidgets.QLabel()
    if nama_objek:
        label.setObjectName(nama_objek)
    label.setPixmap(_pixmap_ikon(nama_ikon, warna, 64).scaled(
        ukuran_ikon, ukuran_ikon,
        QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
    label.setFixedSize(ukuran_kotak, ukuran_kotak)
    label.setAlignment(QtCore.Qt.AlignCenter)
    return label


def _ukuran_aman(lebar, tinggi):
    """Batasi ukuran jendela agar tidak lebih besar dari layar."""
    area = _layar()
    return min(lebar, int(area.width() * 0.95)), min(tinggi, int(area.height() * 0.92))


def _tengahkan(jendela):
    area = _layar()
    jendela.move(area.x() + max(0, (area.width() - jendela.width()) // 2),
                 area.y() + max(0, (area.height() - jendela.height()) // 2))


def _ikon_di_isian(isian, nama_ikon):
    isian.addAction(ikon(nama_ikon, _palet()["redup"]),
                    QtWidgets.QLineEdit.LeadingPosition)


# ----------------------------- login ----------------------------------

def _hias_login(w):
    s = _skala()
    f = s["f"]

    # Logo di atas judul
    logo = _label_ikon("kotak", "#FFFFFF", int(38 * f), int(68 * f), "logo_login")
    w.verticalLayout_card.insertWidget(0, logo, 0, QtCore.Qt.AlignCenter)

    # Kartu: tetap di tengah walau jendela diperbesar
    w.verticalLayout_card.setContentsMargins(int(40 * f), int(30 * f),
                                             int(40 * f), int(30 * f))
    w.verticalLayout_card.setSpacing(s["jarak"])
    w.verticalLayout_root.setContentsMargins(int(28 * f), int(28 * f),
                                             int(28 * f), int(28 * f))
    w.frm_login.setMaximumWidth(520)
    w.verticalLayout_root.setAlignment(w.frm_login, QtCore.Qt.AlignCenter)

    w.horizontalLayout_btns.setSpacing(12)
    w.horizontalLayout_btns.setStretch(0, 2)
    w.horizontalLayout_btns.setStretch(1, 1)

    # Judul dibagi dua baris seimbang, dan tingginya dijamin cukup supaya
    # huruf yang punya "ekor" (seperti j, g, y) tidak terpotong.
    w.lbl_title.setText("Sistem Gudang dan\nDistribusi Hijab")
    for label, baris in ((w.lbl_title, 2), (w.lbl_subtitle, 1), (w.lbl_info, 2)):
        label.ensurePolished()
        label.setMinimumHeight(label.fontMetrics().lineSpacing() * baris + 8)

    _ikon_di_isian(w.txt_username, "orang")
    _ikon_di_isian(w.txt_password, "gembok")

    w.setMinimumSize(0, 0)
    w.resize(*_ukuran_aman(*UKURAN_LOGIN))
    _tengahkan(w)


# ---------------------------- dashboard -------------------------------

_TAB_IKON = {
    "tab_produk": "kotak",
    "tab_toko": "toko",
    "tab_pengiriman": "truk",
    "tab_pengguna": "pengguna",
}


def _hias_dashboard(w):
    s = _skala()
    f = s["f"]
    palet = _palet()

    # Judul header dipersingkat: "Dashboard Admin — Gudang dan ..." -> "Dashboard Admin"
    w.lbl_app_title.setText(w.lbl_app_title.text().split(" — ")[0])

    # Header: logo di kiri, ikon kecil di samping nama pengguna
    header = w.horizontalLayout_header
    header.setContentsMargins(int(18 * f), int(8 * f), int(18 * f), int(8 * f))
    header.setSpacing(12)
    header.insertWidget(0, _label_ikon("kotak", "#FFFFFF", int(24 * f), int(44 * f),
                                       "logo_header"))
    idx = header.indexOf(w.lbl_user_info)
    header.insertWidget(idx, _label_ikon("orang", palet["header_teks"],
                                         int(20 * f), int(24 * f)))
    w.frm_header.setMinimumHeight(int(68 * f))

    w.verticalLayout_main.setContentsMargins(int(20 * f), int(16 * f),
                                             int(20 * f), int(16 * f))
    w.verticalLayout_main.setSpacing(s["jarak"])

    # Tab: ikon + ukuran menyesuaikan layar
    ukuran_ikon = int(22 * f)
    w.tab_widget.setIconSize(QtCore.QSize(ukuran_ikon, ukuran_ikon))
    w.tab_widget.tabBar().setExpanding(False)
    for nama_tab, nama_ikon in _TAB_IKON.items():
        halaman = getattr(w, nama_tab, None)
        if halaman is not None:
            i = w.tab_widget.indexOf(halaman)
            w.tab_widget.setTabIcon(i, ikon(nama_ikon, palet["utama"]))

    # Isi tiap tab: jarak antar elemen lebih lega
    for nama in dir(w):
        if nama.startswith("verticalLayout_") and nama != "verticalLayout_main":
            lay = getattr(w, nama)
            lay.setContentsMargins(int(18 * f), int(18 * f), int(18 * f), int(18 * f))
            lay.setSpacing(s["jarak"])
        elif nama.startswith("horizontalLayout_") and nama != "horizontalLayout_header":
            getattr(w, nama).setSpacing(12)

    if hasattr(w, "txt_cari_produk"):
        _ikon_di_isian(w.txt_cari_produk, "cari")

    w.setMinimumSize(*_ukuran_aman(900, 560))
    w.resize(*_ukuran_aman(*UKURAN_DASHBOARD))
    if not DASHBOARD_PENUH:
        _tengahkan(w)


# ------------------------------ dialog --------------------------------

def _hias_dialog(w):
    s = _skala()
    f = s["f"]

    # Ukuran minimal kaku dari .ui/controller (misal 850x620) dilepas;
    # ukuran minimal kini ditentukan isi dialog itu sendiri.
    w.setMinimumSize(0, 0)
    w.setMaximumSize(QWIDGETSIZE_MAX, QWIDGETSIZE_MAX)

    if w.layout() is not None:
        w.layout().setContentsMargins(int(26 * f), int(22 * f), int(26 * f), int(22 * f))
        w.layout().setSpacing(s["jarak"])

    for form in w.findChildren(QtWidgets.QFormLayout):
        form.setVerticalSpacing(s["jarak"])
        form.setHorizontalSpacing(int(18 * f))

    if hasattr(w, "tbl_item"):          # form pengiriman: lebih besar
        lebar, tinggi = _ukuran_aman(*UKURAN_DIALOG_PENGIRIMAN)
    else:
        hint = w.sizeHint()
        lebar = max(hint.width(), min(LEBAR_MIN_DIALOG, int(_layar().width() * 0.9)))
        tinggi = min(hint.height(), int(_layar().height() * 0.92))

    if w.layout() is not None:
        w.layout().invalidate()
        w.layout().activate()
    w.resize(lebar, tinggi)
    _tengahkan(w)
