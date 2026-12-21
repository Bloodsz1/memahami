import sqlite3

db = sqlite3.connect("rancangan.db")   # buka file database (dibuat kalau belum ada)

db.executescript('''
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
''')
db.execute(
    "INSERT INTO saham (kode, lot, harga_beli, harga_sekarang) VALUES (?, ?, ?, ?)",
    ("ASII", 124, 2000, 2000),
)

db.commit()                          # simpan perubahan secara permanen
db.close()