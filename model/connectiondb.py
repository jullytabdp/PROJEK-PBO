"""Modul koneksi database MySQL (mengikuti pola connectiondb.py modul praktikum)."""

import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "db_gudang_hijab"),
    "use_pure": True,
}


def get_connection():
    """Membuka koneksi MySQL baru dengan use_pure=True."""
    return mysql.connector.connect(**DB_CONFIG)


def _init_mydb():
    """Inisialisasi koneksi awal secara aman agar aplikasi tetap terbuka bila MySQL mati."""
    try:
        return get_connection()
    except Error:
        return None


mydb = _init_mydb()


def get_mydb():
    """Mengembalikan koneksi mydb yang aktif (reconnect otomatis jika terputus)."""
    global mydb
    if mydb is None or not mydb.is_connected():
        mydb = get_connection()
    return mydb
