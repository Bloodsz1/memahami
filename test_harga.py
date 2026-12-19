import json
import pytest
from memahami.harga import baca_harga
from memahami.models import Portofolio


def test_perbarui_harga_dan_baca_harga():
    with open("contoh/respons_eod.json") as f:
        contoh = json.load(f)

    p = Portofolio()
    p.beli("BBCA", 10, 9000)
    p.beli("TLKM", 5, 3000)

    # harga berhasil diambil -> harga_sekarang berubah
    hasil = p.perbarui_harga_otomatis(lambda kode: 1234)
    assert hasil == (["BBCA", "TLKM"], [])
    assert p.daftar["BBCA"].harga_sekarang == 1234

    # harga gagal diambil (None) -> harga lama tidak berubah
    hasil = p.perbarui_harga_otomatis(lambda kode: None)
    assert hasil == ([], ["BBCA", "TLKM"])
    assert p.daftar["BBCA"].harga_sekarang == 1234

    # baca_harga
    assert baca_harga(contoh) == 6050.0
    assert baca_harga({"data": []}) is None
    assert baca_harga(None) is None


def test_beli_tercatat_di_riwayat():
    p = Portofolio()
    p.beli("BBCA", 10, 9000)

    assert "BBCA" in p.daftar
    assert len(p.transaksi) == 1
    assert p.transaksi[0].kode == "BBCA"
    assert p.transaksi[0].jenis == "beli"


def test_jual_lot_berlebih_menimbulkan_error():
    p = Portofolio()
    p.beli("BBCA", 5, 9000)

    with pytest.raises(ValueError):
        p.jual("BBCA", 10, 9000)


def test_jual_semua_lot_menghapus_saham():
    p = Portofolio()
    p.beli("BBCA", 5, 9000)

    p.jual("BBCA", 5, 9500)

    assert "BBCA" not in p.daftar
    assert len(p.transaksi) == 2   # satu beli, satu jual