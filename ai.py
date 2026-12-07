from dotenv import load_dotenv
from google import genai
MODEL="gemini-3.5-flash-lite"

load_dotenv()                  # 1. baca .env, kunci jadi tersedia


def tanya_ai(pertanyaan, konteks=""):
    """Kirim pertanyaan ke Gemini beserta konteks, kembalikan jawaban sebagai teks."""
    pesan = (
        "Kamu asisten yang membantu menjelaskan portofolio saham dalam bahasa Indonesia "
        "yang sederhana. Jawab hanya berdasarkan data di bawah. "
        "Jangan menghitung angka sendiri dan jangan memberi saran beli/jual.\n\n"
        f"DATA:\n{konteks}\n\n"
        f"PERTANYAAN: {pertanyaan}"
    )
    client = genai.Client()        # 2. buat "penelepon" ke Gemini (ambil kunci otomatis)
    response = client.interactions.create(
        model=MODEL,
        input=pesan
    )
    return response.output_text


if __name__ == "__main__":
    data = "BBCA 10 lot, harga beli Rp9.500, harga kini Rp9.000"
    print(tanya_ai("Apakah sahamku sedang untung?", data))