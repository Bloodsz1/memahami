# Pelacak Portofolio Saham

Program sederhana untuk evaluasi kinerja investasi saham IDX.
Proyek belajar Python dasar dan OOP yang terus dikembangkan menuju integrasi AI.

## Fitur
- Beli saham (harga rata-rata dihitung otomatis)
- Jual saham
- Update harga saham, manual atau otomatis dari Marketstack (dengan cache 7 hari)
- Lihat portofolio, saham yang untung, saham terbaik, dan statistik
- Lihat riwayat transaksi
- Tanya AI (Gemini) tentang portofolio
- Untung terealisasi dihitung dan dicatat setiap kali menjual saham
- Data tersimpan otomatis di database SQLite `portofolio.db`

## Cara menjalankan
```
uv run memahami
```

## Menjalankan tes
```
uv run pytest
```

## Struktur kode
```
src/memahami/
├── __init__.py   pintu masuk program (fungsi main)
├── models.py     logika: Saham, Transaksi, Portofolio (tanpa print/input/file)
├── storage.py    simpan dan muat data ke database SQLite
├── migrasi.py    sekali jalan: pindahkan data JSON lama ke database
├── cli.py        menu dan tampilan di terminal
├── harga.py      ambil harga dari Marketstack + cache
└── ai.py         tanya jawab dengan Gemini
```

Aturan pembagian: `models.py` hanya berisi logika, `storage.py` hanya urusan file,
`cli.py` hanya urusan tampilan. Dengan begitu tiap bagian bisa dites dan diganti sendiri-sendiri.

## Konsep Python yang dipakai
1. OOP: class, @property, classmethod
2. json
3. dictionary
4. Looping
5. if statement
6. f-string
7. try/except
8. Datetime
9. Panggilan API
10. File eval untuk mengecek kinerja AI
11. Mengambil dan menyimpan (cache) harga saham dari market
12. Tes otomatis dengan pytest
13. Memecah program menjadi modul (models, storage, cli)
14. Database SQLite: tabel, PRIMARY KEY, INSERT, SELECT, UPSERT, DELETE
15. Migrasi data dari JSON ke database dengan pemeriksaan hasil