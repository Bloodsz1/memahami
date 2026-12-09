import json
from harga import baca_harga

with open("contoh/respons_eod.json") as f:
    contoh = json.load(f)

print(baca_harga(contoh))
print(baca_harga({"data": []}))
print(baca_harga(None))