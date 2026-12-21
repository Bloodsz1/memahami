"""
Penyimpanan: baca dan tulis data portofolio ke file JSON.

Aturan file ini: HANYA urusan file. Tidak ada hitungan atau menu.
Kalau nanti pindah dari JSON ke SQLite, cukup ganti isi file ini,
file lain tidak perlu berubah.
"""
import json
import sqlite3
from memahami.models import Portofolio, Saham, Transaksi

FILE_DATA = "portofolio.json"
FILE_TRANSAKSI = "transaksi.json"


def simpan(portofolio, file_data=FILE_DATA, file_transaksi=FILE_TRANSAKSI):
    """Simpan portofolio dan riwayat transaksi ke file JSON."""
    with open(file_data, "w") as f:
        json.dump([s.to_dict() for s in portofolio.daftar.values()], f, indent=2)
    with open(file_transaksi, "w") as f:
        json.dump([t.to_dict() for t in portofolio.transaksi], f, indent=2)


def muat(file_data=FILE_DATA, file_transaksi=FILE_TRANSAKSI):
    """Baca file JSON lalu kembalikan objek Portofolio yang sudah terisi."""
    portofolio = Portofolio()

    try:
        with open(file_data) as f:
            for data in json.load(f):
                saham = Saham.dari_dict(data)
                portofolio.daftar[saham.kode] = saham
    except FileNotFoundError:
        pass   # pertama kali jalan, file belum ada -> tidak apa-apa

    try:
        with open(file_transaksi) as f:
            for data in json.load(f):
                portofolio.transaksi.append(Transaksi.dari_dict(data))
    except FileNotFoundError:
        pass

    return portofolio


SKEMA = """
CREATE TABLE IF NOT EXISTS saham (
    kode TEXT PRIMARY KEY,
    lot INTEGER NOT NULL,
    harga_beli REAL NOT NULL,
    harga_sekarang REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode TEXT NOT NULL,
    lot INTEGER NOT NULL,
    harga REAL NOT NULL,
    jenis TEXT NOT NULL,
    tanggal TEXT NOT NULL,
    untung_terealisasi REAL NOT NULL DEFAULT 0
);
"""


def buka_database(file_db):
    """Buka database, pastikan kedua tabel ada, lalu kembalikan sambungannya."""
    db = sqlite3.connect(file_db)
    db.executescript(SKEMA)
    return db