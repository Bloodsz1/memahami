import sqlite3

db = sqlite3.connect("latihan.db")   # buka file database (dibuat kalau belum ada)

db.execute('''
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
db.commit()                          # simpan perubahan secara permanen

for baris in db.execute("SELECT kode, lot FROM saham WHERE lot > 5"):
    print(baris)

db.close()