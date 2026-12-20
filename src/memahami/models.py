"""
Logika inti portofolio: Saham, Transaksi, Portofolio.

Aturan file ini: HANYA logika dan hitungan.
Tidak ada print(), input(), atau baca/tulis file di sini.
Dengan begitu file ini gampang dites dan bisa dipakai ulang
(misalnya nanti oleh API atau bot Telegram).
"""
from datetime import date

LEMBAR_PER_LOT = 100          # 1 lot saham di BEI = 100 lembar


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


# ===== CLASS 2: Transaksi -> catatan satu kali beli/jual =====
class Transaksi:
    def __init__(self, kode, lot, harga, jenis, untung_terealisasi=0):
        self.kode = kode.upper()
        self.lot = lot
        self.harga = harga
        self.jenis = jenis  # "beli" atau "jual"
        self.tanggal = date.today()
        self.untung_terealisasi = untung_terealisasi


    def nilai(self):
        return self.lot * LEMBAR_PER_LOT * self.harga

    def to_dict(self):
        return {
            "kode": self.kode,
            "lot": self.lot,
            "harga": self.harga,
            "jenis": self.jenis,
            "tanggal": str(self.tanggal),
            "untung terealisasi": self.untung_terealisasi,
        }

    @classmethod
    def dari_dict(cls, data):
        obj = cls(data["kode"], data["lot"], data["harga"], data["jenis"], data.get("untung terealisasi", 0))
        obj.tanggal = date.fromisoformat(data["tanggal"])
        return obj

    def __str__(self):
        return (f"{self.tanggal} | {self.jenis.upper():<4} | {self.kode:<6} | {self.lot:>4} lot | "
                f"{rupiah(self.harga):>10} per lembar | Total {rupiah(self.nilai()):>12}")


# ===== CLASS 3: Portofolio -> kumpulan banyak Saham + riwayat transaksi =====
class Portofolio:
    def __init__(self):
        self.daftar = {}     # dictionary: {"BBCA": objek Saham, ...}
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

        self.transaksi.append(Transaksi(kode, lot, harga, "beli"))

    def jual(self, kode, lot, harga):
        """Jual saham tertentu. Kalau habis, hapus dari portofolio."""
        kode = kode.upper()
        if kode not in self.daftar:
            raise ValueError(f"Kamu tidak punya saham {kode}.")
        saham = self.daftar[kode]
        if lot > saham.lot:
            raise ValueError(f"Lot {kode} kamu hanya {saham.lot}.")
        untung = lot * LEMBAR_PER_LOT * (harga - saham.harga_beli)
        saham.lot -= lot
        if saham.lot == 0:
            del self.daftar[kode]   # habis -> hapus dari portofolio

        self.transaksi.append(Transaksi(kode, lot, harga, "jual", untung_terealisasi=untung))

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
            harga = pengambil_harga(kode)
            if harga is None:
                gagal.append(kode)
            else:
                saham.harga_sekarang = harga
                berhasil.append(kode)
        return berhasil, gagal

    def total_modal(self):
        """Hitung total modal semua saham di portofolio."""
        return sum(s.modal() for s in self.daftar.values())

    def total_nilai(self):
        """Hitung total nilai sekarang dari semua saham."""
        return sum(s.nilai_sekarang() for s in self.daftar.values())

    def total_untung_terealisasi(self):
        """Jumlahkan untung (atau rugi) dari semua transaksi jual."""
        return sum(t.untung_terealisasi for t in self.transaksi if t.jenis == "jual")
        
    def total_lot(self):
        """Hitung total lot dari semua saham."""
        return sum(s.lot for s in self.daftar.values())

    def saham_untung(self):
        return [s for s in self.daftar.values() if s.sedang_untung()]

    def saham_terbaik(self):
        """Cari saham dengan persentase untung terbesar."""
        terbaik = None
        for saham in self.daftar.values():
            if terbaik is None or saham.persen() > terbaik.persen():
                terbaik = saham
        return terbaik

    def ringkasan_teks(self):
        """Buat ringkasan portofolio dalam bentuk teks untuk dikirim ke AI."""
        if not self.daftar:
            return "Portofolio masih kosong."
        teks = [str(saham) for saham in self.daftar.values()]

        modal, nilai = self.total_modal(), self.total_nilai()
        teks.append(f"Total modal : {rupiah(modal)}")
        teks.append(f"Nilai kini  : {rupiah(nilai)}")
        teks.append(f"Untung/Rugi : {rupiah(nilai - modal, dengan_tanda=True)} ({(nilai - modal) / modal * 100:.2f}%)")

        return "\n".join(teks)