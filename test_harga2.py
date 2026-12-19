from harga import ambil_harga_cache

panggilan = []

def sumber_palsu(kode):
    panggilan.append(kode)
    return 777.0

print(ambil_harga_cache("BBCA", sumber_palsu))
print(ambil_harga_cache("BBCA", sumber_palsu))
print(panggilan)