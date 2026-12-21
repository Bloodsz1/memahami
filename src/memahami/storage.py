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


def simpan_saham(db, saham):
    """Simpan satu Saham. Kalau kodenya sudah ada, perbarui barisnya."""
    db.execute(
        """
        INSERT INTO saham (kode, lot, harga_beli, harga_sekarang)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(kode) DO UPDATE SET
            lot = excluded.lot,
            harga_beli = excluded.harga_beli,
            harga_sekarang = excluded.harga_sekarang
        """,
        (saham.kode, saham.lot, saham.harga_beli, saham.harga_sekarang),
    )
    db.commit()


def muat_saham(db):
    """Baca semua baris tabel saham, kembalikan dictionary {kode: Saham}."""
    hasil = {}
    for kode, lot, harga_beli, harga_sekarang in db.execute(
        "SELECT kode, lot, harga_beli, harga_sekarang FROM saham"
    ):
        hasil[kode] = Saham(kode, lot, harga_beli, harga_sekarang)   # 5
    return hasil


def test_simpan_saham_lalu_muat(tmp_path):
    db = buka_database(tmp_path / "uji.db")
    simpan_saham(db, Saham("ASII", 124, 2000, 2100))

    hasil = muat_saham(db)

    assert hasil["ASII"].lot == 124
    assert hasil["ASII"].harga_beli == 2000
    assert hasil["ASII"].harga_sekarang == 2100
    db.close()


def test_simpan_saham_dua_kali_memperbarui_bukan_menambah(tmp_path):
    db = buka_database(tmp_path / "uji.db")
    simpan_saham(db, Saham("ASII", 124, 2000))
    simpan_saham(db, Saham("ASII", 144, 2100))

    hasil = muat_saham(db)

    assert len(hasil) == 1
    assert hasil["ASII"].lot == 144
    db.close()