"""
Tampilan di terminal: menu, input dari pengguna, dan print hasil.

Aturan file ini: HANYA urusan tampil dan input.
Semua hitungan diserahkan ke models.py, semua urusan file ke storage.py.
"""
from memahami.ai import tanya_ai
from memahami.harga import ambil_harga_cache
from memahami.models import rupiah
from memahami.storage import FILE_DB, buka_database, muat_portofolio, simpan_portofolio


def baca_angka(pesan):
    """Minta input angka. Ulangi terus sampai user mengisi dengan benar."""
    while True:
        try:
            nilai = float(input(pesan))
            if nilai <= 0:
                print("Angka harus lebih dari 0.")
                continue
            return nilai
        except ValueError:
            print("Masukkan angka yang valid.")


def tampilkan_menu():
    print("\n--- PORTOFOLIO SAHAM ---")
    print("1. Beli saham")
    print("2. Jual saham")
    print("3. Update harga saham")
    print("4. Lihat portofolio")
    print("5. Lihat saham yang sedang untung")
    print("6. Lihat saham terbaik")
    print("7. Lihat statistik portofolio")
    print("8. Lihat riwayat transaksi")
    print("9. Tanya AI tentang portofolio")
    print("10. Ambil harga terbaru dari Marketstack")
    print("0. Keluar")


def tampilkan_portofolio(portofolio):
    """Tampilkan semua saham beserta total modal, nilai kini, dan untung/rugi."""
    if not portofolio.daftar:
        print("\nPortofolio masih kosong.")
        return
    print("\n" + "=" * 85)
    for saham in portofolio.daftar.values():
        print(saham)
    print("=" * 85)
    modal, nilai = portofolio.total_modal(), portofolio.total_nilai()
    pl = nilai - modal
    persen = pl / modal * 100 if modal else 0
    print(f"Total modal : {rupiah(modal)}")
    print(f"Nilai kini  : {rupiah(nilai)}")
    print(f"Untung/Rugi : {rupiah(pl, dengan_tanda=True)} ({persen:.2f}%)")


def tampilkan_statistik(portofolio):
    print("\n--- STATISTIK PORTOFOLIO ---")
    print(f"Jumlah jenis saham : {len(portofolio.daftar)}")
    print(f"Total seluruh lot  : {portofolio.total_lot()}")
    print(f"Untung terealiasi : {rupiah(portofolio.total_untung_terealisasi(), dengan_tanda=True)}")

    terbaik = portofolio.saham_terbaik()
    if terbaik:
        print(f"Saham terbaik      : {terbaik.kode}")
    else:
        print("Portofolio masih kosong.")


def tampilkan_riwayat(portofolio):
    """Tampilkan semua transaksi yang pernah dilakukan."""
    if not portofolio.transaksi:
        print("\nBelum ada transaksi.")
        return
    print("\n--- RIWAYAT TRANSAKSI ---")
    for t in portofolio.transaksi:
        print(t)


def menu_tanya_ai(portofolio):
    """Menu 9: minta pertanyaan lalu kirim ke AI bersama ringkasan portofolio."""
    konteks = portofolio.ringkasan_teks()
    print("=== KONTEKS YANG DIKIRIM ===")
    print(konteks)
    pertanyaan = input("Masukkan pertanyaan untuk AI: ")
    if not pertanyaan.strip():
        print("pertanyaan tidak boleh kosong")
        return
    try:
        jawaban = tanya_ai(pertanyaan, konteks)
        print("\n ==== Jawaban AI ====")
        print(jawaban)
    except Exception as error:
        print(f"Gagal menghubungi AI. Cek internet atau coba lagi nanti. Detail: {error}")


def menu_ambil_harga(portofolio):
    """Menu 10: perbarui harga semua saham dari Marketstack (pakai cache kalau masih baru)."""
    if not portofolio.daftar:
        print("Portofolio masih kosong.")
        return
    print("Mengambil harga (harga tersimpan dipakai kalau masih baru)...")
    try:
        berhasil, gagal = portofolio.perbarui_harga_otomatis(ambil_harga_cache)
        daftar_berhasil = ", ".join(berhasil) or "-"
        daftar_gagal = ", ".join(gagal) or "-"
        print(f"Berhasil diperbarui: {daftar_berhasil}")
        print(f"Gagal              : {daftar_gagal}")
    except Exception as error:
        print(f"Gagal memperbarui harga. Detail: {error}")


def main():
    db = buka_database(FILE_DB)
    portofolio = muat_portofolio(db)

    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu: ").strip()

        try:
            if pilihan == "1":
                kode = input("Kode saham (mis. BBCA): ")
                lot = int(baca_angka("Jumlah lot: "))
                harga = baca_angka("Harga beli per lembar: ")
                portofolio.beli(kode, lot, harga)
                print("Berhasil ditambahkan.")
            elif pilihan == "2":
                kode = input("Kode saham: ")
                lot = int(baca_angka("Jumlah lot dijual: "))
                harga = baca_angka("Harga jual per lembar: ")
                portofolio.jual(kode, lot, harga)
                print("Berhasil dijual.")
            elif pilihan == "3":
                kode = input("Kode saham: ")
                harga = baca_angka("Harga sekarang per lembar: ")
                portofolio.update_harga(kode, harga)
                print("Harga diperbarui.")
            elif pilihan == "4":
                tampilkan_portofolio(portofolio)
            elif pilihan == "5":
                untung = portofolio.saham_untung()
                if not untung:
                    print("Belum ada saham yang untung.")
                for saham in untung:
                    print(saham)
            elif pilihan == "6":
                terbaik = portofolio.saham_terbaik()
                if terbaik:
                    print("Saham terbaik saat ini:")
                    print(terbaik)
                else:
                    print("Portofolio kosong.")
            elif pilihan == "7":
                tampilkan_statistik(portofolio)
            elif pilihan == "8":
                tampilkan_riwayat(portofolio)
            elif pilihan == "9":
                menu_tanya_ai(portofolio)
            elif pilihan == "10":
                menu_ambil_harga(portofolio)
            elif pilihan == "0":
                print("Data tersimpan. Sampai jumpa!")
                break
            else:
                print("Menu tidak dikenal.")
        except ValueError as error:
            print(f"Error: {error}")

        simpan_portofolio(db, portofolio)

    db.close()


if __name__ == "__main__":
    main()