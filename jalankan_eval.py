from memahami.ai import tanya_ai
from kasus_eval import KONTEKS, KASUS

jumlah_lulus = 0

for kasus in KASUS:
    pertanyaan = kasus["pertanyaan"]
    print(f"\n=== {pertanyaan} ===")
    jawaban = tanya_ai(pertanyaan, KONTEKS)
    print(jawaban)
    jawaban_kecil = jawaban.lower()

    lulus = True

    for kata in kasus["harus_ada"]:
        if kata.lower() not in jawaban_kecil:
            print(f"  GAGAL: kata wajib '{kata}' tidak ada")
            lulus = False

    for kata in kasus["tidak_boleh_ada"]:
        if kata.lower() in jawaban_kecil:
            print(f"  GAGAL: kata terlarang '{kata}' muncul")
            lulus = False

    if lulus:
        print("  LULUS")
        jumlah_lulus += 1

print(f"\nSkor: {jumlah_lulus} dari {len(KASUS)} lulus")


