import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

URL = "https://api.marketstack.com/v2/eod/latest"


def ambil_harga_terakhir(kode):
    """Ambil harga penutupan terakhir sebuah saham IDX dari Marketstack."""
    kunci = os.getenv("MARKETSTACK_API_KEY")
    simbol = kode.upper() + ".JK"

    parameter = {
        "access_key": kunci,     # 1. isi dengan variabel yang menyimpan kunci
        "symbols": simbol,        # 2. isi dengan variabel yang menyimpan simbol
    }

    try:
        respons = requests.get(URL, params=parameter, timeout=10)   # 3. isi dengan variabel parameter
        respons.raise_for_status()
        return respons.json()
    except requests.HTTPError as error:
        print(f"Marketstack menolak permintaan (kode {error.response.status_code}).")
        print("Isi balasan:", error.response.text)
        return None
    except requests.RequestException:
        print("Gagal terhubung ke Marketstack.")
        return None


def baca_harga(respons):
    """Ambil harga penutupan dari balasan Marketstack. Kembalikan None kalau datanya kosong."""
    if not respons or not respons.get("data"):
        return None
    return respons["data"][0]["close"]     # isi kunci harga penutupan


if __name__ == "__main__":
    hasil = ambil_harga_terakhir("BBCA")
    if hasil is not None:
        os.makedirs("contoh", exist_ok=True)
        with open("contoh/respons_eod.json", "w") as f:
            json.dump(hasil, f, indent=2)
        print("Tersimpan di contoh/respons_eod.json")