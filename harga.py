import os
import json
import requests
from datetime import date
from dotenv import load_dotenv

load_dotenv()

URL = "https://api.marketstack.com/v2/eod/latest"
FILE_CACHE = "cache_harga.json"
MASA_BERLAKU_HARI = 7     # harga tersimpan dianggap masih baru selama 7 hari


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


def ambil_harga(kode):
    """Harga penutupan terakhir sebuah saham IDX sebagai angka, atau None kalau gagal."""
    respons = ambil_harga_terakhir(kode)
    return baca_harga(respons)


def ambil_harga_cache(kode, sumber=ambil_harga):
    """Pakai harga tersimpan kalau masih baru, kalau tidak panggil sumber."""
    kode = kode.upper()
    hari_ini = date.today()

    try:
        with open(FILE_CACHE) as f:
            cache = json.load(f)
    except FileNotFoundError:
        cache = {}

    if kode in cache:
        tanggal_ambil = date.fromisoformat(cache[kode]["tanggal"])
        umur = (hari_ini - tanggal_ambil).days
        if umur < MASA_BERLAKU_HARI:
            return cache[kode]["harga"]

    harga = sumber(kode)
    if harga is not None:
        cache[kode] = {"harga": harga, "tanggal": hari_ini.isoformat()}
        with open(FILE_CACHE, "w") as f:
            json.dump(cache, f, indent=2)
    return harga