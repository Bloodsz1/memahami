import json
from harga import baca_harga
from portofolio_saham import Portofolio

with open("contoh/respons_eod.json") as f:
    contoh = json.load(f)

p = Portofolio()
p.beli("BBCA", 10, 9000)
p.beli("TLKM", 5, 3000)


print(p.perbarui_harga_otomatis(lambda kode: 1234))
print(p.daftar["BBCA"].harga_sekarang)

print(p.perbarui_harga_otomatis(lambda kode: None))
print(p.daftar["BBCA"].harga_sekarang)
print(baca_harga(contoh))
print(baca_harga({"data": []}))
print(baca_harga(None))