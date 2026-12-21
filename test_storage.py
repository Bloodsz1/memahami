import pytest
from memahami.models import Portofolio, Saham
from memahami.storage import buka_database, muat, muat_saham, simpan, simpan_saham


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
