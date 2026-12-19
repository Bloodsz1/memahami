from memahami.harga import ambil_harga_cache


def test_cache_hanya_memanggil_sumber_sekali(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)   # cache ditulis di folder sementara
    panggilan = []

    def sumber_palsu(kode):
        panggilan.append(kode)
        return 777.0

    assert ambil_harga_cache("BBCA", sumber_palsu) == 777.0
    assert ambil_harga_cache("BBCA", sumber_palsu) == 777.0
    assert panggilan == ["BBCA"]   # panggilan kedua dilayani cache