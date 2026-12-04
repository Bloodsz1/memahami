from dotenv import load_dotenv
from google import genai

load_dotenv()                  # 1. baca .env, kunci jadi tersedia

client = genai.Client()        # 2. buat "penelepon" ke Gemini (ambil kunci otomatis)

jawaban = client.interactions.create(
    model="gemini-3.5-flash-lite",        # 3. isi dari AI Studio / dokumentasi
    input="Jelaskan apa itu lot saham dalam dua kalimat",
)
print(jawaban.output_text)     # 4. cetak jawabannya