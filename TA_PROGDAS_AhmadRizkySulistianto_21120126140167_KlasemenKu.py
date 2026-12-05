# KlasemenKu - Aplikasi Pencatat Hasil dan Klasemen Turnamen Otomatis
# Tugas Akhir Praktikum Pemrograman Dasar
# Cara menjalankan: python TA_PROGDAS_AhmadRizkySulistianto_21120126140167_KlasemenKu.py

import json
import math
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from tkinter import font as tkfont

# aturan poin
POIN_MENANG = 3
POIN_SERI = 1
POIN_KALAH = 0

# data disimpan di folder yang sama dengan program ini
FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_klasemenku.json")

# warna tema: biru tua dan biru terang
NAVY = "#0B2A4A"
NAVY_TUA = "#071E38"
KARTU = "#103659"
BIRU = "#1B94DE"
BIRU_TERANG = "#42ABEE"
BIRU_TUA = "#14548F"
BIRU_MUDA = "#9CC4EA"
PUTIH = "#FFFFFF"
BARIS_1 = "#18598C"
BARIS_2 = "#134C7A"
GARIS = "#4F82B8"

TINGGI_HEADER = 96


class Tim:
    """Statistik satu tim (satu baris di klasemen)."""

    def __init__(self, nama):
        self.nama = nama
        self.main = 0
        self.menang = 0
        self.seri = 0
        self.kalah = 0
        self.skor_masuk = 0
        self.skor_kemasukan = 0
        self.poin = 0

    def selisih(self):
        return self.skor_masuk - self.skor_kemasukan


def kunci_urut(tim):
    # urutan: poin terbanyak, lalu selisih terbesar, lalu skor masuk terbanyak, lalu nama A-Z
    # tanda minus dipakai supaya angka yang lebih besar berada di atas
    return (-tim.poin, -tim.selisih(), -tim.skor_masuk, tim.nama.lower())


def hitung_klasemen(daftar_tim, riwayat):
    """Menghitung klasemen dari daftar tim dan riwayat pertandingan."""
    tabel = {}                      # dictionary: nama tim -> objek Tim
    for nama in daftar_tim:
        tabel[nama] = Tim(nama)

    for p in riwayat:
        if p["tim_a"] not in tabel or p["tim_b"] not in tabel:
            continue                # lewati data yang timnya tidak ada
        a = tabel[p["tim_a"]]
        b = tabel[p["tim_b"]]

        a.main += 1
        b.main += 1
        a.skor_masuk += p["skor_a"]
        a.skor_kemasukan += p["skor_b"]
        b.skor_masuk += p["skor_b"]
        b.skor_kemasukan += p["skor_a"]

        if p["skor_a"] > p["skor_b"]:
            a.menang += 1
            b.kalah += 1
            a.poin += POIN_MENANG
            b.poin += POIN_KALAH
        elif p["skor_a"] < p["skor_b"]:
            b.menang += 1
            a.kalah += 1
            b.poin += POIN_MENANG
            a.poin += POIN_KALAH
        else:
            a.seri += 1
            b.seri += 1
            a.poin += POIN_SERI
            b.poin += POIN_SERI

    klasemen = list(tabel.values())
    klasemen.sort(key=kunci_urut)
    return klasemen


def simpan_data(daftar_tim, riwayat):
    data = {"tim": daftar_tim, "pertandingan": riwayat}
    with open(FILE_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def muat_data():
    """Membaca data dari berkas. Kalau belum ada atau rusak, mulai dari data kosong."""
    daftar_tim = []
    riwayat = []
    try:
        with open(FILE_DATA, "r", encoding="utf-8") as f:
            data = json.load(f)
        for nama in data["tim"]:
            daftar_tim.append(str(nama))
        for p in data["pertandingan"]:
            riwayat.append({"tim_a": str(p["tim_a"]), "skor_a": int(p["skor_a"]),
                            "skor_b": int(p["skor_b"]), "tim_b": str(p["tim_b"])})
    except (OSError, ValueError, KeyError, TypeError):
        return [], []
    return daftar_tim, riwayat


# ---------- bagian tampilan ----------
def pilih_font():
    """Memakai Montserrat kalau terpasang, kalau tidak Segoe UI atau Arial."""
    terpasang = tkfont.families()
    for nama in ("Montserrat", "Segoe UI", "Arial"):
        if nama in terpasang:
            return nama
    return "Helvetica"


def renggang(teks):
    """KLASEMEN menjadi K L A S E M E N."""
    return " ".join(teks)


def gambar_gelombang(kanvas, pusat_x, pusat_y, sudut_awal, sudut_akhir):
    """Menggambar garis gelombang yang melengkung dari satu sudut."""
    for garis in range(11):
        titik = []
        for derajat in range(sudut_awal, sudut_akhir + 1, 3):
            sudut = math.radians(derajat)
            jari = 30 + garis * 9 + 8 * math.sin(sudut * 3 + garis * 0.5)
            titik.append(pusat_x + jari * math.cos(sudut))
            titik.append(pusat_y + jari * math.sin(sudut))
        kanvas.create_line(titik, smooth=True, fill=GARIS)


def buat_tabel(induk, kolom, tinggi):
    """Membuat tabel dengan scrollbar. Isi kolom: (id, judul, lebar)."""
    bingkai = tk.Frame(induk, bg=KARTU)
    bingkai.pack(fill="both", expand=True)

    nama_kolom = []
    for k in kolom:
        nama_kolom.append(k[0])
    tabel = ttk.Treeview(bingkai, columns=nama_kolom, show="headings", height=tinggi,
                         selectmode="browse")
    for id_kolom, judul, lebar in kolom:
        tabel.heading(id_kolom, text=judul)
        tabel.column(id_kolom, width=lebar, anchor="center", stretch=False)
    tabel.tag_configure("ganjil", background=BARIS_1)
    tabel.tag_configure("genap", background=BARIS_2)

    gulung = ttk.Scrollbar(bingkai, orient="vertical", command=tabel.yview)
    tabel.configure(yscrollcommand=gulung.set)
    tabel.pack(side="left", fill="both", expand=True)
    gulung.pack(side="right", fill="y")
    return tabel


class AplikasiKlasemenKu:
    def __init__(self, root):
        self.root = root
        self.font = pilih_font()
        self.root.title("KlasemenKu")

        lebar, tinggi = 1000, 640
        x = max(0, (root.winfo_screenwidth() - lebar) // 2)
        y = max(0, (root.winfo_screenheight() - tinggi) // 2 - 20)
        self.root.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        self.root.minsize(lebar, tinggi)

        self.siapkan_tema()

        # data utama program: daftar nama tim dan daftar pertandingan
        self.daftar_tim, self.riwayat = muat_data()

        self.buat_header()
        self.buat_petunjuk()
        self.buat_isi()
        self.tampilkan_semua()
        self.isian_tim.focus_set()

    # ---------- tema dan komponen ----------
    def siapkan_tema(self):
        f = self.font
        self.root.configure(bg=NAVY)
        for nama in ("TkDefaultFont", "TkTextFont", "TkHeadingFont"):
            tkfont.nametofont(nama).configure(family=f, size=10)

        gaya = ttk.Style()
        gaya.theme_use("clam")
        gaya.configure("Treeview", background=BARIS_1, fieldbackground=KARTU,
                       foreground=PUTIH, rowheight=26, borderwidth=0, bordercolor=KARTU,
                       lightcolor=KARTU, darkcolor=KARTU)
        gaya.map("Treeview", background=[("selected", BIRU)],
                 foreground=[("selected", PUTIH)])
        gaya.configure("Treeview.Heading", background=BIRU, foreground=PUTIH, relief="flat",
                       font=(f, 9, "bold"), padding=6, bordercolor=KARTU,
                       lightcolor=KARTU, darkcolor=KARTU)
        gaya.map("Treeview.Heading", background=[("active", BIRU_TERANG)])
        gaya.configure("Vertical.TScrollbar", background=BIRU, troughcolor=KARTU,
                       bordercolor=KARTU, lightcolor=BIRU, darkcolor=BIRU, arrowcolor=PUTIH)
        gaya.map("Vertical.TScrollbar", background=[("active", BIRU_TERANG)])
        gaya.configure("TCombobox", fieldbackground=PUTIH, background=BIRU, foreground=BIRU_TUA,
                       arrowcolor=PUTIH, bordercolor=KARTU, lightcolor=BIRU, darkcolor=BIRU,
                       padding=4)
        gaya.map("TCombobox", fieldbackground=[("readonly", PUTIH)],
                 foreground=[("readonly", BIRU_TUA)],
                 selectbackground=[("readonly", PUTIH)],
                 selectforeground=[("readonly", BIRU_TUA)],
                 background=[("active", BIRU_TERANG)])

        # daftar pilihan milik combobox
        self.root.option_add("*TCombobox*Listbox.background", PUTIH)
        self.root.option_add("*TCombobox*Listbox.foreground", BIRU_TUA)
        self.root.option_add("*TCombobox*Listbox.selectBackground", BIRU)
        self.root.option_add("*TCombobox*Listbox.selectForeground", PUTIH)

    def buat_kartu(self, induk, nomor, judul):
        """Kotak bernomor. Mengembalikan kotaknya dan bagian isinya."""
        kartu = tk.Frame(induk, bg=KARTU)
        kepala = tk.Frame(kartu, bg=KARTU)
        kepala.pack(fill="x")
        tk.Label(kepala, text=nomor, bg=BIRU, fg=PUTIH, padx=13, pady=5,
                 font=(self.font, 12, "bold")).pack(side="left")
        tk.Label(kepala, text=renggang(judul), bg=KARTU, fg=PUTIH,
                 font=(self.font, 10, "bold")).pack(side="left", padx=14)
        isi = tk.Frame(kartu, bg=KARTU)
        isi.pack(fill="both", expand=True, padx=12, pady=12)
        return kartu, isi

    def buat_tombol(self, induk, teks, perintah, utama=False):
        if utama:
            warna, sorot, huruf, cincin = BIRU, BIRU_TERANG, PUTIH, PUTIH
        else:
            warna, sorot, huruf, cincin = PUTIH, "#D6E8F8", BIRU_TUA, BIRU
        # cincin di pinggir tombol hanya terlihat saat tombol dipilih lewat keyboard
        return tk.Button(induk, text=teks, command=perintah, bg=warna, fg=huruf,
                         activebackground=sorot, activeforeground=huruf,
                         font=(self.font, 9, "bold"), relief="flat", bd=0, padx=14, pady=5,
                         cursor="hand2", highlightthickness=2,
                         highlightbackground=warna, highlightcolor=cincin)

    def buat_isian(self, induk, lebar, ukuran=11, rata="left"):
        return tk.Entry(induk, width=lebar, justify=rata, font=(self.font, ukuran, "bold"),
                        bg=PUTIH, fg=BIRU_TUA, insertbackground=BIRU_TUA, relief="flat",
                        highlightthickness=2, highlightbackground=PUTIH, highlightcolor=BIRU)

    # ---------- susunan layar ----------
    def buat_header(self):
        self.kanvas = tk.Canvas(self.root, height=TINGGI_HEADER, bg=NAVY_TUA,
                                highlightthickness=0)
        self.kanvas.pack(fill="x")
        self.kanvas.bind("<Configure>", self.gambar_header)

    def gambar_header(self, event=None):
        kanvas = self.kanvas
        kanvas.delete("all")
        lebar = kanvas.winfo_width()
        gambar_gelombang(kanvas, lebar, 0, 90, 180)
        kanvas.create_text(28, 27, anchor="w", fill=BIRU_MUDA, font=(self.font, 9),
                           text=renggang("APLIKASI PENCATAT HASIL TURNAMEN"))
        kanvas.create_text(28, 61, anchor="w", fill=PUTIH, font=(self.font, 26, "bold"),
                           text=renggang("KLASEMENKU"))

        # kotak aturan poin di kanan
        aturan = f"POIN: MENANG {POIN_MENANG}, SERI {POIN_SERI}, KALAH {POIN_KALAH}"
        teks = kanvas.create_text(lebar - 44, 48, anchor="e", fill=PUTIH,
                                  font=(self.font, 10, "bold"), text=aturan)
        x1, y1, x2, y2 = kanvas.bbox(teks)
        kotak = kanvas.create_rectangle(x1 - 16, y1 - 8, x2 + 16, y2 + 8, fill=BIRU, width=0)
        kanvas.tag_lower(kotak, teks)

    def buat_petunjuk(self):
        bar = tk.Frame(self.root, bg=KARTU)
        bar.pack(fill="x")
        tk.Label(bar, text="LANGKAH", bg=BIRU, fg=PUTIH, padx=16, pady=7,
                 font=(self.font, 9, "bold")).pack(side="left")
        self.teks_petunjuk = tk.Label(bar, bg=KARTU, fg=PUTIH)
        self.teks_petunjuk.pack(side="left", padx=14)
        self.teks_hitung = tk.Label(bar, bg=KARTU, fg=BIRU_MUDA)
        self.teks_hitung.pack(side="right", padx=16)

    def buat_isi(self):
        isi = tk.Frame(self.root, bg=NAVY)
        isi.pack(fill="both", expand=True, padx=14, pady=14)
        kiri = tk.Frame(isi, bg=NAVY)
        kiri.pack(side="left", fill="y")
        kanan = tk.Frame(isi, bg=NAVY)
        kanan.pack(side="left", fill="both", expand=True, padx=(14, 0))
        self.buat_kolom_kiri(kiri)
        self.buat_kolom_kanan(kanan)

    def buat_kolom_kiri(self, kiri):
        # kotak 1: tambah tim
        kartu, isi = self.buat_kartu(kiri, "1", "TAMBAH TIM")
        kartu.pack(fill="x")
        isi.columnconfigure(0, weight=1)
        self.isian_tim = self.buat_isian(isi, 16)
        self.isian_tim.grid(row=0, column=0, sticky="ew", ipady=4)
        self.isian_tim.bind("<Return>", self.tekan_enter)
        self.buat_tombol(isi, "Tambah", self.tambah_tim, True).grid(
            row=0, column=1, sticky="ns", padx=(8, 0))

        # kotak 2: catat hasil pertandingan
        kartu, isi = self.buat_kartu(kiri, "2", "CATAT HASIL")
        kartu.pack(fill="x", pady=14)
        isi.columnconfigure(1, weight=1)
        isi.columnconfigure(3, weight=1)
        tk.Label(isi, text="Tim A", bg=KARTU, fg=BIRU_MUDA).grid(
            row=0, column=0, sticky="w", padx=(0, 10))
        self.pilih_a = ttk.Combobox(isi, state="readonly", width=20)
        self.pilih_a.grid(row=0, column=1, columnspan=3, sticky="ew", pady=4)
        tk.Label(isi, text="Skor", bg=KARTU, fg=BIRU_MUDA).grid(
            row=1, column=0, sticky="w", padx=(0, 10))
        self.isian_skor_a = self.buat_isian(isi, 4, 14, "center")
        self.isian_skor_a.grid(row=1, column=1, sticky="e", pady=4, ipady=3)
        tk.Label(isi, text="-", bg=KARTU, fg=PUTIH, font=(self.font, 14, "bold")).grid(
            row=1, column=2, padx=8)
        self.isian_skor_b = self.buat_isian(isi, 4, 14, "center")
        self.isian_skor_b.grid(row=1, column=3, sticky="w", pady=4, ipady=3)
        self.isian_skor_b.bind("<Return>", self.tekan_enter_skor)
        tk.Label(isi, text="Tim B", bg=KARTU, fg=BIRU_MUDA).grid(
            row=2, column=0, sticky="w", padx=(0, 10))
        self.pilih_b = ttk.Combobox(isi, state="readonly", width=20)
        self.pilih_b.grid(row=2, column=1, columnspan=3, sticky="ew", pady=4)
        self.buat_tombol(isi, "Simpan hasil", self.simpan_hasil, True).grid(
            row=3, column=0, columnspan=4, sticky="ew", pady=(8, 0))

        self.buat_tombol(kiri, "Atur ulang turnamen", self.atur_ulang).pack(fill="x")

        # hiasan gelombang di pojok kiri bawah
        self.kanvas_kiri = tk.Canvas(kiri, bg=NAVY, width=1, height=1, highlightthickness=0)
        self.kanvas_kiri.pack(fill="both", expand=True)
        self.kanvas_kiri.bind("<Configure>", self.gambar_hiasan_kiri)

    def gambar_hiasan_kiri(self, event):
        self.kanvas_kiri.delete("all")
        gambar_gelombang(self.kanvas_kiri, 0, event.height, 270, 360)

    def buat_kolom_kanan(self, kanan):
        # kotak 3: klasemen
        kartu, isi = self.buat_kartu(kanan, "3", "KLASEMEN")
        kartu.pack(fill="both", expand=True)
        kolom_klasemen = [("no", "NO.", 44), ("tim", "TIM", 150), ("main", "MAIN", 52),
                          ("menang", "M", 40), ("seri", "S", 40), ("kalah", "K", 40),
                          ("sm", "SM", 48), ("sk", "SK", 48), ("selisih", "+/-", 52),
                          ("poin", "POIN", 60)]
        self.tabel_klasemen = buat_tabel(isi, kolom_klasemen, 6)
        self.tabel_klasemen.column("tim", anchor="w", stretch=True)
        self.tabel_klasemen.heading("tim", anchor="w")
        self.tabel_klasemen.tag_configure("juara", background=PUTIH, foreground=BIRU_TUA,
                                          font=(self.font, 10, "bold"))
        bawah = tk.Frame(isi, bg=KARTU)
        bawah.pack(fill="x", pady=(8, 0))
        tk.Label(bawah, bg=KARTU, fg=BIRU_MUDA, font=(self.font, 8),
                 text="M menang, S seri, K kalah, SM skor masuk, SK skor kemasukan, +/- selisih"
                 ).pack(side="left")
        self.buat_tombol(bawah, "Hapus tim terpilih", self.hapus_tim).pack(side="right")

        # kotak 4: riwayat pertandingan
        kartu, isi = self.buat_kartu(kanan, "4", "RIWAYAT PERTANDINGAN")
        kartu.pack(fill="x", pady=(14, 0))
        samping = tk.Frame(isi, bg=KARTU)
        samping.pack(side="right", fill="y", padx=(12, 0))
        self.buat_tombol(samping, "Koreksi skor", self.koreksi_skor).pack(fill="x")
        self.buat_tombol(samping, "Hapus pertandingan", self.hapus_pertandingan).pack(
            fill="x", pady=(8, 0))
        kolom_riwayat = [("no", "NO.", 44), ("tim_a", "TIM A", 130), ("skor", "SKOR", 80),
                         ("tim_b", "TIM B", 130)]
        self.tabel_riwayat = buat_tabel(isi, kolom_riwayat, 3)
        self.tabel_riwayat.column("tim_a", anchor="w", stretch=True)
        self.tabel_riwayat.column("tim_b", anchor="w", stretch=True)
        self.tabel_riwayat.heading("tim_a", anchor="w")
        self.tabel_riwayat.heading("tim_b", anchor="w")

    # ---------- menampilkan data ke layar ----------
    def tampilkan_semua(self):
        self.tampilkan_tim()
        self.tampilkan_klasemen()
        self.tampilkan_riwayat()
        self.tampilkan_petunjuk()

    def tampilkan_tim(self):
        self.pilih_a["values"] = self.daftar_tim
        self.pilih_b["values"] = self.daftar_tim
        # kosongkan pilihan kalau timnya sudah dihapus
        if self.pilih_a.get() not in self.daftar_tim:
            self.pilih_a.set("")
        if self.pilih_b.get() not in self.daftar_tim:
            self.pilih_b.set("")

    def tampilkan_klasemen(self):
        for baris in self.tabel_klasemen.get_children():
            self.tabel_klasemen.delete(baris)
        klasemen = hitung_klasemen(self.daftar_tim, self.riwayat)
        for i in range(len(klasemen)):
            t = klasemen[i]
            if i == 0 and t.main > 0:
                warna = "juara"             # juara sementara
            elif i % 2 == 0:
                warna = "ganjil"
            else:
                warna = "genap"
            self.tabel_klasemen.insert("", "end", iid=t.nama, tags=(warna,), values=(
                f"{i + 1}.", t.nama.upper(), t.main, t.menang, t.seri, t.kalah,
                t.skor_masuk, t.skor_kemasukan, t.selisih(), t.poin))

    def tampilkan_riwayat(self):
        for baris in self.tabel_riwayat.get_children():
            self.tabel_riwayat.delete(baris)
        for i in range(len(self.riwayat)):
            p = self.riwayat[i]
            if i % 2 == 0:
                warna = "ganjil"
            else:
                warna = "genap"
            self.tabel_riwayat.insert("", "end", iid=str(i), tags=(warna,), values=(
                f"{i + 1}.", p["tim_a"].upper(), f"{p['skor_a']} - {p['skor_b']}",
                p["tim_b"].upper()))

    def tampilkan_petunjuk(self):
        jumlah_tim = len(self.daftar_tim)
        jumlah_laga = len(self.riwayat)
        if jumlah_tim < 2:
            teks = "Tambahkan minimal 2 tim di kotak 1."
        elif jumlah_laga == 0:
            teks = "Pilih dua tim di kotak 2, isi skornya, lalu klik Simpan hasil."
        else:
            teks = "Klasemen terhitung otomatis. Salah skor? Pilih pertandingan di riwayat."
        self.teks_petunjuk.config(text=teks)
        self.teks_hitung.config(text=f"{jumlah_tim} tim   |   {jumlah_laga} pertandingan")

    def simpan(self):
        try:
            simpan_data(self.daftar_tim, self.riwayat)
        except OSError:
            messagebox.showwarning("Peringatan", "Data tidak bisa disimpan ke berkas.")

    # ---------- aksi tombol ----------
    def tekan_enter(self, event):
        self.tambah_tim()

    def tekan_enter_skor(self, event):
        self.simpan_hasil()

    def tambah_tim(self):
        nama = self.isian_tim.get().strip()
        if nama == "":
            messagebox.showwarning("Peringatan", "Nama tim tidak boleh kosong.")
            return
        if len(nama) > 20:
            messagebox.showwarning("Peringatan", "Nama tim maksimal 20 huruf.")
            return
        for tim in self.daftar_tim:
            if tim.lower() == nama.lower():
                messagebox.showwarning("Peringatan", "Nama tim itu sudah ada.")
                return

        self.daftar_tim.append(nama)
        self.isian_tim.delete(0, "end")
        self.simpan()
        self.tampilkan_semua()
        self.isian_tim.focus_set()

    def hapus_tim(self):
        pilihan = self.tabel_klasemen.selection()
        if len(pilihan) == 0:
            messagebox.showinfo("Info", "Klik dulu tim di tabel klasemen yang mau dihapus.")
            return
        nama = pilihan[0]               # nama tim dipakai sebagai id baris
        pesan = f"Hapus tim {nama}? Semua pertandingannya juga akan dihapus."
        if not messagebox.askyesno("Konfirmasi", pesan):
            return

        self.daftar_tim.remove(nama)
        riwayat_baru = []
        for p in self.riwayat:
            if p["tim_a"] != nama and p["tim_b"] != nama:
                riwayat_baru.append(p)
        self.riwayat = riwayat_baru
        self.simpan()
        self.tampilkan_semua()

    def simpan_hasil(self):
        tim_a = self.pilih_a.get()
        tim_b = self.pilih_b.get()
        if tim_a == "" or tim_b == "":
            messagebox.showwarning("Peringatan", "Pilih Tim A dan Tim B dulu.")
            return
        if tim_a == tim_b:
            messagebox.showwarning("Peringatan", "Tim A dan Tim B tidak boleh sama.")
            return
        try:
            skor_a = int(self.isian_skor_a.get())
            skor_b = int(self.isian_skor_b.get())
        except ValueError:
            messagebox.showwarning("Peringatan", "Skor harus berupa angka bulat.")
            return
        if skor_a < 0 or skor_a > 99 or skor_b < 0 or skor_b > 99:
            messagebox.showwarning("Peringatan", "Skor harus antara 0 sampai 99.")
            return

        self.riwayat.append({"tim_a": tim_a, "skor_a": skor_a, "skor_b": skor_b, "tim_b": tim_b})
        self.isian_skor_a.delete(0, "end")
        self.isian_skor_b.delete(0, "end")
        self.simpan()
        self.tampilkan_semua()
        self.isian_skor_a.focus_set()

    def koreksi_skor(self):
        pilihan = self.tabel_riwayat.selection()
        if len(pilihan) == 0:
            messagebox.showinfo("Info", "Pilih dulu satu pertandingan di tabel riwayat.")
            return
        p = self.riwayat[int(pilihan[0])]

        skor_a = simpledialog.askinteger("Koreksi Skor", f"Skor baru {p['tim_a']}:",
                                         initialvalue=p["skor_a"], minvalue=0, maxvalue=99,
                                         parent=self.root)
        if skor_a is None:          # dibatalkan
            return
        skor_b = simpledialog.askinteger("Koreksi Skor", f"Skor baru {p['tim_b']}:",
                                         initialvalue=p["skor_b"], minvalue=0, maxvalue=99,
                                         parent=self.root)
        if skor_b is None:
            return

        p["skor_a"] = skor_a
        p["skor_b"] = skor_b
        self.simpan()
        self.tampilkan_semua()

    def hapus_pertandingan(self):
        pilihan = self.tabel_riwayat.selection()
        if len(pilihan) == 0:
            messagebox.showinfo("Info", "Pilih dulu satu pertandingan di tabel riwayat.")
            return
        if messagebox.askyesno("Konfirmasi", "Hapus pertandingan yang dipilih?"):
            del self.riwayat[int(pilihan[0])]
            self.simpan()
            self.tampilkan_semua()

    def atur_ulang(self):
        if messagebox.askyesno("Konfirmasi", "Semua tim dan pertandingan akan dihapus. Lanjutkan?"):
            self.daftar_tim = []
            self.riwayat = []
            self.simpan()
            self.tampilkan_semua()


def main():
    root = tk.Tk()
    AplikasiKlasemenKu(root)
    root.mainloop()


if __name__ == "__main__":
    main()
