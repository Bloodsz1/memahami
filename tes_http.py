import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("MARKETSTACK_API_KEY")
hasil = requests.get("https://api.marketstack.com/v2/eod/latest", params={"symbols": "BBCA.JK", "access_key": key})
with open("harga_saham.json", "w", encoding="utf-8") as f:
    json.dump(hasil.json(), f, indent=2)

# 2. Baca lagi dari file
with open("harga_saham.json", "r", encoding="utf-8") as f:
    isi = json.load(f)


print(hasil.status_code)
print(hasil.text)