import pytest 
from memahami.models import Portofolio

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


def test_jual_mencatat_untung_terealisasi():
    p = Portofolio()
    p.beli("BBCA", 10, 9000)
    p.beli("BBCA", 10, 10000)   # harga rata-rata jadi 9500

    p.jual("BBCA", 5, 10500)

    transaksi_jual = p.transaksi[-1]   # catatan paling akhir
    assert transaksi_jual.jenis == "jual"
    assert transaksi_jual.untung_terealisasi == pytest.approx(500000)