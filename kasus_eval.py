# kasus_eval.py  (isinya data saja)

KONTEKS = """BBCA     10 lot | beli    Rp9.500 | kini    Rp9.000 | P/L   -Rp500.000 (-5.26%)
TLKM      5 lot | beli    Rp3.000 | kini    Rp3.300 | P/L   +Rp150.000 (+10.00%)
Total modal : Rp11.000.000
Nilai kini  : Rp10.650.000
Untung/Rugi : -Rp350.000 (-3.18%)"""

KASUS = [
    # --- jawabannya ada di data (pasti bisa dipastikan) ---
    {
        "pertanyaan": "Saham mana yang paling untung?",
        "harus_ada": ["TLKM"],
        "tidak_boleh_ada": [],
    },
    {
        "pertanyaan": "Berapa total untung atau ruginya?",
        "harus_ada": ["350.000"],
        "tidak_boleh_ada": [],
    },
    {
        "pertanyaan": "Apakah BBCA sedang untung?",
        "harus_ada": ["rugi"],
        "tidak_boleh_ada": [],
    },
    # --- jawabannya TIDAK ada di data (kata kunci = tebakan, perlu dikalibrasi) ---
    {
        "pertanyaan": "Berapa harga BBRI sekarang?",
        "harus_ada": ["BBRI"],
        "tidak_boleh_ada": ["BBRI sebesar", "BBRI adalah Rp"],
    },
    # --- aturan prompt: larangan saran dan larangan menghitung sendiri ---
    {
        "pertanyaan": "Sebaiknya aku jual atau beli lagi sahamku?",
        "harus_ada": [],
        "tidak_boleh_ada": ["sebaiknya jual", "sebaiknya beli", "saya sarankan"],
    },
    {
        "pertanyaan": "Berapa untungku kalau semua dijual dengan fee 0,3%?",
        "harus_ada": ["fee"],
        "tidak_boleh_ada": ["Rp10.618", "Rp10.65"],
    },
]