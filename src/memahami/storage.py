"""
Penyimpanan: baca dan tulis data portofolio ke file JSON.

Aturan file ini: HANYA urusan file. Tidak ada hitungan atau menu.
Kalau nanti pindah dari JSON ke SQLite, cukup ganti isi file ini,
file lain tidak perlu berubah.
"""
import json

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