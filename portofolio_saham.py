"""
Pelacak Portofolio Saham (IDX) - project belajar Python dasar + OOP.

Konsep yang dipakai:
- Python dasar : variabel, if/else, loop, fungsi, dictionary, f-string, try/except
- OOP          : class, __init__, method, @property, @classmethod, __str__
- File         : simpan & baca data dengan JSON
"""
import json
from datetime import date
from ai import tanya_ai
from harga import ambil_harga_cache

LEMBAR_PER_LOT = 100          # 1 lot saham di BEI = 100 lembar
FILE_DATA = "portofolio.json"
FILE_TRANSAKSI = "transaksi.json"


def rupiah(angka, dengan_tanda=False):
    """Ubah angka jadi format rupiah: 1500000 -> +Rp1.500.000"""
    teks = f"{abs(angka):,.0f}".replace(",", ".")
    if angka < 0:
        return f"-Rp{teks}"
    elif angka > 0 and dengan_tanda:
        return f"+Rp{teks}"
    else:
        return f"Rp{teks}"


# ===== CLASS 1: Saham -> mewakili SATU saham yang kamu pegang =====
class Saham:
    def __init__(self, kode, lot, harga_beli, harga_sekarang=None):
        self.kode = kode.upper()
        self.lot = lot
        self.harga_beli = harga_beli
        # kalau harga sekarang belum diisi, anggap sama dengan harga beli
        self.harga_sekarang = harga_sekarang or harga_beli

    @property
    def lembar(self):
        """Jumlah lembar = lot x 100. Dipanggil tanpa tanda kurung: saham.lembar"""
        return self.lot * LEMBAR_PER_LOT

    def modal(self):
        return self.lembar * self.harga_beli

    def nilai_sekarang(self):
        return self.lembar * self.harga_sekarang

    def untung_rugi(self):
        return self.nilai_sekarang() - self.modal()

    def persen(self):
        if self.modal() == 0:
            return 0
        return self.untung_rugi() / self.modal() * 100

    def sedang_untung(self):
        return self.untung_rugi() > 0

    def to_dict(self):
        """Ubah objek jadi dictionary supaya bisa disimpan ke JSON."""
        return {
            "kode": self.kode,
            "lot": self.lot,
            "harga_beli": self.harga_beli,
            "harga_sekarang": self.harga_sekarang,
        }

    @classmethod
    def dari_dict(cls, data):
        """Kebalikan to_dict: bikin objek Saham dari dictionary."""
        return cls(data["kode"], data["lot"], data["harga_beli"], data["harga_sekarang"])

    def __str__(self):
        tanda = "+" if self.untung_rugi() >= 0 else ""
        return (f"{self.kode:<6} {self.lot:>4} lot | beli {rupiah(self.harga_beli):>10} "
                f"| kini {rupiah(self.harga_sekarang):>10} "
                f"| P/L {rupiah(self.untung_rugi(), dengan_tanda=True):>12} ({tanda}{self.persen():.2f}%)")

# ===== CLASS 2: Transaksi -> Recapt Transaksi =====
class Transaksi:
    def __init__(self, kode, lot, harga, jenis):
        self.kode = kode.upper()
        self.lot = lot
        self.harga = harga
        self.jenis = jenis  # "beli" atau "jual"
        self.tanggal = date.today()

    def nilai(self):
        return self.lot * LEMBAR_PER_LOT * self.harga

    def to_dict(self):
        return {
            "kode": self.kode,
            "lot": self.lot,
            "harga": self.harga,
            "jenis": self.jenis,
            "tanggal": str(self.tanggal),
        }

    @classmethod
    def dari_dict(cls, data):
        obj = cls(data["kode"], data["lot"], data["harga"], data["jenis"])
        obj.tanggal = date.fromisoformat(data["tanggal"])
        return obj

    def __str__(self):
        return (f"{self.tanggal} | {self.jenis.upper():<4} | {self.kode:<6} | {self.lot:>4} lot | "
                f"{rupiah(self.harga):>10} per lembar | Total {rupiah(self.nilai()):>12}")


# ===== CLASS 3: Portofolio -> kumpulan banyak Saham =====
class Portofolio:
    def __init__(self):
        self.daftar = {}   # dictionary: {"BBCA": objek Saham, ...}
        self.transaksi = []  # list of Transaksi

    def beli(self, kode, lot, harga):
        """Beli saham baru atau tambah saham yang sudah ada."""
        kode = kode.upper()
        if kode in self.daftar:
            # sudah punya -> hitung harga rata-rata (average price)
            lama = self.daftar[kode]
            total_modal = lama.modal() + lot * LEMBAR_PER_LOT * harga
            total_lot = lama.lot + lot
            lama.harga_beli = total_modal / (total_lot * LEMBAR_PER_LOT)
            lama.lot = total_lot
            lama.harga_sekarang = harga
        else:
            self.daftar[kode] = Saham(kode, lot, harga)

        transaksi_baru = Transaksi(kode, lot, harga, "beli")
        self.transaksi.append(transaksi_baru)

    def jual(self, kode, lot, harga):
        """Jual saham tertentu. Kalau habis, hapus dari portofolio."""
        kode = kode.upper()
        if kode not in self.daftar:
            raise ValueError(f"Kamu tidak punya saham {kode}.")
        saham = self.daftar[kode]
        if lot > saham.lot:
            raise ValueError(f"Lot {kode} kamu hanya {saham.lot}.")
        saham.lot -= lot
        if saham.lot == 0:
            del self.daftar[kode]   # habis -> hapus dari portofolio
        
        catatan_transaksi = Transaksi(kode, lot, harga, "jual")
        self.transaksi.append(catatan_transaksi)

    def update_harga(self, kode, harga):
        """Update harga sekarang untuk saham tertentu."""
        kode = kode.upper()
        if kode not in self.daftar:
            raise ValueError(f"Kamu tidak punya saham {kode}.")
        self.daftar[kode].harga_sekarang = harga


    def perbarui_harga_otomatis(self, pengambil_harga):
        """Perbarui harga_sekarang semua saham. Kembalikan dua daftar kode: berhasil dan gagal."""
        berhasil = []
        gagal = []
        for kode, saham in self.daftar.items():
            harga = pengambil_harga(kode)    # 1. panggil pengambil_harga dengan kode
            if harga is None:
                gagal.append(kode)
            else:
                saham.harga_sekarang = harga   # 2. ubah harga_sekarang saham ini jadi harga
                berhasil.append(kode)
        return berhasil, gagal


    def total_modal(self):
        """Hitung total modal semua saham di portofolio."""
        return sum(s.modal() for s in self.daftar.values())

    def total_nilai(self):
        """Hitung total nilai sekarang dari semua saham."""
        return sum(s.nilai_sekarang() for s in self.daftar.values())

    def saham_untung(self):
        hasil = []
        for saham in self.daftar.values():
            if saham.sedang_untung():
                hasil.append(saham)
        return hasil

    def tampilkan(self):
        """Tampilkan semua saham di portofolio beserta total modal, nilai kini, dan untung/rugi."""
        if not self.daftar:
            print("\nPortofolio masih kosong.")
            return
        print("\n" + "=" * 85)
        for saham in self.daftar.values():
            print(saham)
        print("=" * 85)
        modal, nilai = self.total_modal(), self.total_nilai()
        pl = nilai - modal
        persen = pl / modal * 100 if modal else 0
        print(f"Total modal : {rupiah(modal)}")
        print(f"Nilai kini  : {rupiah(nilai)}")
        print(f"Untung/Rugi : {rupiah(pl, dengan_tanda=True)} ({persen:.2f}%)")

    def simpan(self):
        """Simpan data portofolio ke file JSON."""
        with open(FILE_DATA, "w") as f:
            json.dump([s.to_dict() for s in self.daftar.values()], f, indent=2)

    def simpan_transaksi(self):
        """Simpan riwayat transaksi ke file JSON."""
        with open (FILE_TRANSAKSI, "w") as f:
            json.dump ([t.to_dict() for t in self.transaksi], f, indent=2)
            
    def muat(self):
        try:
            with open(FILE_DATA) as f:
                for data in json.load(f):
                    saham = Saham.dari_dict(data)
                    self.daftar[saham.kode] = saham
        except FileNotFoundError:
            pass   # pertama kali jalan, file belum ada -> tidak apa-apa


    def muat_transaksi(self):
        """Baca riwayat transaksi dari file JSON."""
        try:
            with open(FILE_TRANSAKSI) as f:
                for data in json.load(f):
                    self.transaksi.append(Transaksi.dari_dict(data))
        except FileNotFoundError:
            pass

    def saham_terbaik(self):
        """Cari saham dengan persentase untung terbesar."""
        terbaik = None
        for saham in self.daftar.values():
            if terbaik is None or saham.persen() > terbaik.persen():
                terbaik = saham
        return terbaik

    def statistik(self):
        jumlah_saham = len(self.daftar)

        total_lot = sum(
            saham.lot for saham in self.daftar.values()
        )

        print("\n--- STATISTIK PORTOFOLIO ---")
        print(f"Jumlah jenis saham : {jumlah_saham}")
        print(f"Total seluruh lot  : {total_lot}")

        terbaik = self.saham_terbaik()

        if terbaik:
            print(f"Saham terbaik      : {terbaik.kode}")
        else:
            print("Portofolio masih kosong.")

    def tampilkan_riwayat(self):
        """Tampilkan semua transaksi yang pernah dilakukan."""
        if not self.transaksi:
            print("\nBelum ada transaksi.")
            return
        print("\n--- RIWAYAT TRANSAKSI ---")
        for t in self.transaksi:
            print(t)


    def ringkasan_teks(self):
        """Buat ringkasan portofolio dalam bentuk teks untuk dikirim ke AI."""
        if not self.daftar:
            return "Portofolio masih kosong."
        teks = []
        for saham in self.daftar.values():
            teks.append(str(saham))

        modal, nilai = self.total_modal(), self.total_nilai()
        teks.append(f"Total modal : {rupiah(modal)}")
        teks.append(f"Nilai kini  : {rupiah(nilai)}")
        teks.append(f"Untung/Rugi : {rupiah(nilai - modal, dengan_tanda=True)} ({(nilai - modal) / modal * 100:.2f}%)")

        return "\n".join(teks)
        
                    
# ===== Program utama: menu interaktif =====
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


def main():
    portofolio = Portofolio()
    portofolio.muat()
    portofolio.muat_transaksi()

    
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
                portofolio.tampilkan()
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
                portofolio.statistik()
            elif pilihan == "8":
                portofolio.tampilkan_riwayat()
            elif pilihan == "9":
                menu_tanya_ai(portofolio)
            elif pilihan == "10":
                if not portofolio.daftar:
                    print("Portofolio masih kosong.")
                else:
                    print("Mengambil harga (harga tersimpan dipakai kalau masih baru)...")
                    try:
                        berhasil, gagal = portofolio.perbarui_harga_otomatis(ambil_harga_cache)
                        print(f"Berhasil diperbarui: {", ".join(berhasil) or "-"}")
                        print(f"Gagal              : {", ".join(gagal) or "-"}")
                    except Exception as error:
                        print(f"Gagal memperbarui harga. Detail: {error}")
            elif pilihan == "0":
                print("Data tersimpan. Sampai jumpa!")
                break
            else:
                print("Menu tidak dikenal.")
        except ValueError as error:
            print(f"Error: {error}")

        portofolio.simpan()   # simpan otomatis setiap selesai aksi
        portofolio.simpan_transaksi() 


if __name__ == "__main__":
    main()