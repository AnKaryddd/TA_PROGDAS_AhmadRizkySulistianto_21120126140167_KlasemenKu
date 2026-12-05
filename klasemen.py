import json
import os

# aturan poin
POIN_MENANG = 3
POIN_SERI = 1
POIN_KALAH = 0

# data disimpan di folder yang sama dengan program ini
FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_klasemenku.json")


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