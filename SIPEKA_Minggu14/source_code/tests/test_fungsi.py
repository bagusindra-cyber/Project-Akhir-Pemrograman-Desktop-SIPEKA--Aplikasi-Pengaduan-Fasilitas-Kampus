import csv
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from functions import auth, data_awal, db, kategori, laporan, lokasi, pengaduan, penugasan, petugas, pengguna

db.LOKASI_DB = os.path.join(tempfile.mkdtemp(), "uji.db")
data_awal.siapkan_database()

hasil_uji = []


def harus_error(fungsi, *argumen):
    try:
        fungsi(*argumen)
    except ValueError as e:
        return str(e)
    raise AssertionError("Seharusnya error")


def skenario(nama):
    def pembungkus(fungsi):
        fungsi()
        hasil_uji.append(nama)
        print("LOLOS  " + nama)
    return pembungkus


def data(**ubah):
    isi = {"tanggal": "2026-12-03", "nama_pelapor": "Uji", "nama_fasilitas": "Kipas angin", "deskripsi": "Mati",
           "urgensi": "Sedang", "id_kategori": 2, "id_lokasi": 2}
    isi.update(ubah)
    return isi


admin = auth.login("admin", "admin123")
operator = auth.login("operator", "operator123")


@skenario("S01 Login benar, salah, kosong, dan akun nonaktif")
def _():
    assert admin["role"] == "admin" and operator["role"] == "operator"
    assert "salah" in harus_error(auth.login, "admin", "xxx")
    assert "salah" in harus_error(auth.login, "tidakada", "xxx")
    assert "wajib" in harus_error(auth.login, "", "")
    assert "nonaktif" in harus_error(auth.login, "operator2", "operator123")
    tersimpan = db.jalankan("SELECT password_hash FROM users WHERE username = 'admin'")[0][0]
    assert "admin123" not in tersimpan and "$" in tersimpan


@skenario("S02 Multi-role: hak akses Admin berbeda dari Operator")
def _():
    for aksi in ["tugaskan", "tolak_pengaduan", "hapus_pengaduan", "kelola_master", "kelola_pengguna"]:
        assert auth.boleh("admin", aksi) and not auth.boleh("operator", aksi)
    id_p = pengaduan.ambil_semua("Papan")[0]["id_pengaduan"]
    assert "Admin" in harus_error(penugasan.tugaskan, id_p, 1, "2026-12-31", operator)
    assert "Admin" in harus_error(penugasan.tolak, id_p, "alasan", operator)
    assert "Admin" in harus_error(pengaduan.hapus, id_p, operator)


@skenario("S03 Tambah pengaduan: tiket otomatis per bulan dan riwayat awal")
def _():
    assert pengaduan.tambah(data(), operator) == "PGD-202612-0003"
    assert pengaduan.tambah(data(tanggal="2027-01-05", nama_fasilitas="Meja"), operator) == "PGD-202701-0001"
    id_p = pengaduan.ambil_semua("Kipas")[0]["id_pengaduan"]
    riwayat = pengaduan.ambil_riwayat(id_p)
    assert len(riwayat) == 1 and riwayat[0]["status_baru"] == "Diajukan"


@skenario("S04 Validasi: kolom wajib kosong dan pengaduan duplikat aktif")
def _():
    assert "pelapor" in harus_error(pengaduan.tambah, data(nama_pelapor=" "), operator)
    assert "fasilitas" in harus_error(pengaduan.tambah, data(nama_fasilitas=""), operator)
    assert "Deskripsi" in harus_error(pengaduan.tambah, data(deskripsi=""), operator)
    assert "pengaduan aktif" in harus_error(pengaduan.tambah, data(nama_fasilitas="KIPAS ANGIN"), admin)


@skenario("S05 Ubah pengaduan: pemilik, bukan pemilik, dan status bukan Diajukan")
def _():
    id_p = pengaduan.ambil_semua("Kipas")[0]["id_pengaduan"]
    pengaduan.ubah(id_p, data(deskripsi="Mati total"), operator)
    assert pengaduan.ambil_satu(id_p)["deskripsi"] == "Mati total"
    pengaduan.tambah(data(nama_fasilitas="Lampu koridor", id_kategori=1, id_lokasi=1), admin)
    milik_admin = pengaduan.ambil_semua("Lampu koridor")[0]["id_pengaduan"]
    assert "sendiri" in harus_error(pengaduan.ubah, milik_admin, data(nama_fasilitas="Lampu koridor", id_kategori=1, id_lokasi=1), operator)
    pengaduan.ubah(milik_admin, data(nama_fasilitas="Lampu koridor", id_kategori=1, id_lokasi=1, deskripsi="Berkedip"), admin)
    assert pengaduan.ambil_satu(milik_admin)["deskripsi"] == "Berkedip"
    selesai = pengaduan.ambil_semua("", "Selesai")[0]["id_pengaduan"]
    assert "Diajukan" in harus_error(pengaduan.ubah, selesai, data(), admin)


@skenario("S06 Alur bisnis lengkap: Diajukan - Ditugaskan - Diproses - Selesai")
def _():
    id_p = pengaduan.ambil_semua("Kipas")[0]["id_pengaduan"]
    penugasan.tugaskan(id_p, 2, "2026-12-31", admin)
    assert pengaduan.ambil_satu(id_p)["status"] == "Ditugaskan"
    assert penugasan.hitung_beban(2) == 2
    penugasan.mulai_proses(id_p, operator)
    assert pengaduan.ambil_satu(id_p)["status"] == "Diproses"
    penugasan.selesaikan(id_p, "Kipas diganti", operator)
    assert pengaduan.ambil_satu(id_p)["status"] == "Selesai"
    assert penugasan.hitung_beban(2) == 1
    assert [r["status_baru"] for r in pengaduan.ambil_riwayat(id_p)] == ["Diajukan", "Ditugaskan", "Diproses", "Selesai"]
    tugas = pengaduan.ambil_penugasan(id_p)[0]
    assert tugas["status_tugas"] == "Selesai" and tugas["hasil_penanganan"] == "Kipas diganti"


@skenario("S07 Aturan urutan status: loncat dan mundur ditolak")
def _():
    id_diajukan = pengaduan.ambil_semua("Papan")[0]["id_pengaduan"]
    assert "tidak boleh berubah" in harus_error(penugasan.mulai_proses, id_diajukan, admin)
    assert "tidak boleh berubah" in harus_error(penugasan.selesaikan, id_diajukan, "x", admin)
    id_selesai = pengaduan.ambil_semua("", "Selesai")[0]["id_pengaduan"]
    assert "tidak boleh berubah" in harus_error(penugasan.tugaskan, id_selesai, 1, "2026-12-31", admin)
    assert "tidak boleh berubah" in harus_error(penugasan.tolak, id_selesai, "x", admin)


@skenario("S08 Aturan penugasan: beban maksimal 3, petugas nonaktif, target tanggal")
def _():
    petugas.tambah("Petugas Uji", "Umum", "0")
    id_uji = [p for p in petugas.ambil_semua() if p["nama_petugas"] == "Petugas Uji"][0]["id_petugas"]
    for nama in ["Alat 1", "Alat 2", "Alat 3", "Alat 4"]:
        pengaduan.tambah(data(nama_fasilitas=nama, tanggal="2026-12-03"), admin)
    ids = [pengaduan.ambil_semua(n)[0]["id_pengaduan"] for n in ["Alat 1", "Alat 2", "Alat 3", "Alat 4"]]
    for id_p in ids[:3]:
        penugasan.tugaskan(id_p, id_uji, "2026-12-31", admin)
    assert "3 tugas aktif" in harus_error(penugasan.tugaskan, ids[3], id_uji, "2026-12-31", admin)
    petugas.ubah_aktif(id_uji, 0)
    assert "aktif" in harus_error(penugasan.tugaskan, ids[3], id_uji, "2026-12-31", admin)
    assert "lebih awal" in harus_error(penugasan.tugaskan, ids[3], 1, "2020-01-01", admin)
    assert "Format" in harus_error(penugasan.tugaskan, ids[3], 1, "31-12-2026", admin)
    assert pengaduan.ambil_satu(ids[3])["status"] == "Diajukan"


@skenario("S09 Penolakan wajib alasan dan tercatat di riwayat")
def _():
    id_p = pengaduan.ambil_semua("Meja")[0]["id_pengaduan"]
    assert "Alasan" in harus_error(penugasan.tolak, id_p, "  ", admin)
    penugasan.tolak(id_p, "Bukan fasilitas kampus", admin)
    assert pengaduan.ambil_satu(id_p)["status"] == "Ditolak"
    assert pengaduan.ambil_riwayat(id_p)[-1]["catatan"] == "Bukan fasilitas kampus"


@skenario("S10 Selesai wajib hasil penanganan dan transaksi tidak setengah jalan")
def _():
    id_p = pengaduan.ambil_semua("Alat 1")[0]["id_pengaduan"]
    penugasan.mulai_proses(id_p, operator)
    assert "Hasil" in harus_error(penugasan.selesaikan, id_p, " ", operator)
    assert pengaduan.ambil_satu(id_p)["status"] == "Diproses"
    sebelum = len(pengaduan.ambil_riwayat(id_p))
    try:
        db.jalankan_transaksi([("UPDATE pengaduan SET status = 'Selesai' WHERE id_pengaduan = ?", (id_p,)),
                               ("INSERT INTO riwayat_status (id_pengaduan, id_user, status_baru) VALUES (?, ?, NULL)", (id_p, 1))])
    except Exception:
        pass
    assert pengaduan.ambil_satu(id_p)["status"] == "Diproses"
    assert len(pengaduan.ambil_riwayat(id_p)) == sebelum


@skenario("S11 Hapus pengaduan: hanya Admin dan hanya Diajukan/Ditolak")
def _():
    id_selesai = pengaduan.ambil_semua("", "Selesai")[0]["id_pengaduan"]
    assert "Diajukan atau Ditolak" in harus_error(pengaduan.hapus, id_selesai, admin)
    id_tolak = pengaduan.ambil_semua("Meja")[0]["id_pengaduan"]
    pengaduan.hapus(id_tolak, admin)
    assert len(pengaduan.ambil_semua("Meja")) == 0
    assert len(db.jalankan("SELECT * FROM riwayat_status WHERE id_pengaduan = ?", (id_tolak,))) == 0


@skenario("S12 Pencarian dan filter: kata kunci, status, kategori, rentang tanggal")
def _():
    assert len(pengaduan.ambil_semua("proyektor")) == 1
    assert len(pengaduan.ambil_semua("PGD-202610")) == 2
    assert len(pengaduan.ambil_semua("", "Ditolak")) == 1
    assert len(pengaduan.ambil_semua("", "", 1)) == 3
    assert len(pengaduan.ambil_semua("", "", 0, "2026-11-01", "2026-11-30")) == 4
    assert len(pengaduan.ambil_semua("AC", "Diajukan", 2, "2026-12-01", "2026-12-31")) == 1
    assert len(pengaduan.ambil_semua("tidak-ada-kata-ini")) == 0


@skenario("S13 Laporan: rekap status, kategori, bulan, kinerja petugas, riwayat")
def _():
    kolom, baris = laporan.rekap_per_status("2026-01-01", "2026-12-31")
    assert kolom == ["Status", "Jumlah"] and sum(b[1] for b in baris) == len(pengaduan.ambil_semua("", "", 0, "2026-01-01", "2026-12-31"))
    kolom, baris = laporan.rekap_per_kategori("2026-01-01", "2026-12-31")
    assert len(baris) == len(kategori.ambil_semua())
    kolom, baris = laporan.rekap_per_bulan("2026-10-01", "2026-10-31")
    assert baris == [["2026-10", 2, 2]]
    kolom, baris = laporan.kinerja_petugas("2026-01-01", "2026-12-31")
    budi = [b for b in baris if b[0] == "Budi Santoso"][0]
    assert budi[1] == 2 and budi[2] == 2 and budi[4] == 3.0, budi
    kolom, baris = laporan.riwayat_penyelesaian("2026-10-01", "2026-11-30")
    assert len(baris) == 3 and baris[0][5] == 4
    assert laporan.ambil_laporan("Kinerja petugas", "2026-01-01", "2026-12-31")[0][0] == "Petugas"


@skenario("S14 Ekspor CSV menghasilkan berkas yang bisa dibaca kembali")
def _():
    kolom, baris = laporan.rekap_per_kategori("2026-01-01", "2026-12-31")
    nama = os.path.join(tempfile.mkdtemp(), "rekap.csv")
    laporan.ekspor_csv(nama, kolom, baris)
    with open(nama, encoding="utf-8-sig", newline="") as berkas:
        isi = list(csv.reader(berkas))
    assert isi[0] == kolom and len(isi) == len(baris) + 1


@skenario("S15 Data master dan pengguna: CRUD dan aturan integritas")
def _():
    kategori.tambah("Jaringan")
    assert "sudah ada" in harus_error(kategori.tambah, "Jaringan")
    assert "dipakai" in harus_error(kategori.hapus, 1)
    lokasi.tambah("Gedung D", "R.1")
    assert "sudah ada" in harus_error(lokasi.tambah, "Gedung D", "R.1")
    id_lok = [x for x in lokasi.ambil_semua() if x["nama_gedung"] == "Gedung D"][0]["id_lokasi"]
    lokasi.ubah(id_lok, "Gedung D", "R.2")
    lokasi.hapus(id_lok)
    assert "nonaktifkan" in harus_error(petugas.hapus, 1)
    pengguna.tambah("baru", "Pengguna Baru", "rahasia1", "operator")
    assert "sudah dipakai" in harus_error(pengguna.tambah, "baru", "X", "rahasia1", "operator")
    assert "minimal 6" in harus_error(pengguna.tambah, "lain", "X", "123", "operator")
    id_baru = [u for u in pengguna.ambil_semua() if u["username"] == "baru"][0]["id_user"]
    pengguna.reset_password(id_baru, "gantipw1")
    assert auth.login("baru", "gantipw1")["role"] == "operator"
    pengguna.ubah_aktif(id_baru, 0, admin)
    assert "nonaktif" in harus_error(auth.login, "baru", "gantipw1")
    assert "dirinya sendiri" in harus_error(pengguna.ubah_aktif, admin["id_user"], 0, admin)
    assert "role akun Anda" in harus_error(pengguna.ubah, admin["id_user"], "A", "operator", admin)
    pengguna.hapus(id_baru, admin)
    assert "nonaktifkan" in harus_error(pengguna.hapus, operator["id_user"], admin)


print()
print("TOTAL " + str(len(hasil_uji)) + " SKENARIO LOLOS")
