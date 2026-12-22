from datetime import date

import pytest
from memahami.models import Portofolio, Saham, Transaksi
from memahami.storage import (
    buka_database, muat, muat_saham, muat_transaksi,
    simpan, simpan_saham, simpan_transaksi,
)


def test_simpan_lalu_muat_menghasilkan_data_yang_sama(tmp_path):
    file_data = tmp_path / "portofolio.json"
    file_transaksi = tmp_path / "transaksi.json"

    p = Portofolio()
    p.beli("BBCA", 10, 9000)
    p.beli("TLKM", 5, 3000)
    p.jual("BBCA", 4, 9500)   # untung 4 x 100 x 500 = 200.000

    simpan(p, file_data, file_transaksi)
    hasil = muat(file_data, file_transaksi)

    assert hasil.daftar["BBCA"].lot == 6
    assert hasil.daftar["TLKM"].harga_beli == 3000
    assert len(hasil.transaksi) == 3
    assert hasil.total_untung_terealisasi() == pytest.approx(200000)


def test_muat_tanpa_file_menghasilkan_portofolio_kosong(tmp_path):
    hasil = muat(tmp_path / "tidak_ada.json", tmp_path / "tidak_ada_juga.json")

    assert hasil.daftar == {}
    assert hasil.transaksi == []


def test_buka_database_membuat_dua_tabel(tmp_path):
    db = buka_database(tmp_path / "uji.db")

    perintah = "SELECT name FROM sqlite_master WHERE type = 'table'"
    nama_tabel = {baris[0]for baris in db.execute(perintah)} 

    assert "saham" in nama_tabel
    assert "transaksi" in nama_tabel
    db.close()


def test_buka_database_dua_kali_tidak_error(tmp_path):
    buka_database(tmp_path / "uji.db").close
    buka_database(tmp_path / "uji.db").close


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


def test_simpan_transaksi_lalu_muat(tmp_path):
    db = buka_database(tmp_path / "uji.db")
    simpan_transaksi(db, Transaksi("BBCA", 10, 9000, "beli"))
    simpan_transaksi(db, Transaksi("BBCA", 5, 10500, "jual", 750000))

    hasil = muat_transaksi(db)

    assert len(hasil) == 2
    assert hasil[0].jenis == "beli"
    assert hasil[0].tanggal == date.today()
    assert hasil[1].jenis == "jual"
    assert hasil[1].untung_terealisasi == pytest.approx(750000)
    db.close()


def test_simpan_transaksi_dua_kali_menambah_dua_baris(tmp_path):
    db = buka_database(tmp_path / "uji.db")
    simpan_transaksi(db, Transaksi("BBCA", 10, 9000, "beli"))
    simpan_transaksi(db, Transaksi("BBCA", 10, 9000, "beli"))

    assert len(muat_transaksi(db)) == 2
    db.close()