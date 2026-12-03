from datetime import date, datetime

from functions import auth, pengaduan
from functions.db import jalankan, jalankan_transaksi

BATAS_BEBAN = 3


def hari_ini():
    return date.today().isoformat()


def cek_tanggal(teks):
    try:
        datetime.strptime(teks, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Format tanggal harus YYYY-MM-DD.")


def ambil_petugas_dengan_beban():
    return jalankan("""SELECT pt.id_petugas, pt.nama_petugas, pt.bidang, COUNT(t.id_penugasan) AS beban
                       FROM petugas pt
                       LEFT JOIN penugasan t ON t.id_petugas = pt.id_petugas AND t.status_tugas = 'Aktif'
                       WHERE pt.aktif = 1 GROUP BY pt.id_petugas ORDER BY pt.nama_petugas""")


def hitung_beban(id_petugas):
    hasil = jalankan("SELECT COUNT(*) AS n FROM penugasan WHERE id_petugas = ? AND status_tugas = 'Aktif'",
                     (id_petugas,))
    return hasil[0]["n"]


def tugaskan(id_pengaduan, id_petugas, target_selesai, user):
    if not auth.boleh(user["role"], "tugaskan"):
        raise ValueError("Hanya Admin yang dapat menugaskan petugas.")
    data = pengaduan.ambil_satu(id_pengaduan)
    pengaduan.cek_transisi(data["status"], "Ditugaskan")
    petugas = jalankan("SELECT * FROM petugas WHERE id_petugas = ?", (id_petugas,))
    if len(petugas) == 0 or petugas[0]["aktif"] == 0:
        raise ValueError("Petugas harus berstatus aktif.")
    if hitung_beban(id_petugas) >= BATAS_BEBAN:
        raise ValueError("Petugas sudah memiliki " + str(BATAS_BEBAN) + " tugas aktif.")
    cek_tanggal(target_selesai)
    tanggal_tugas = hari_ini()
    if target_selesai < tanggal_tugas:
        raise ValueError("Target selesai tidak boleh lebih awal dari tanggal penugasan.")
    jalankan_transaksi([
        ("""INSERT INTO penugasan (id_pengaduan, id_petugas, ditugaskan_oleh, tanggal_tugas, target_selesai)
            VALUES (?, ?, ?, ?, ?)""", (id_pengaduan, id_petugas, user["id_user"], tanggal_tugas, target_selesai)),
        ("UPDATE pengaduan SET status = 'Ditugaskan' WHERE id_pengaduan = ?", (id_pengaduan,)),
        pengaduan.perintah_riwayat(id_pengaduan, user["id_user"], "Diajukan", "Ditugaskan",
                                   "Petugas: " + petugas[0]["nama_petugas"]),
    ])


def tolak(id_pengaduan, alasan, user):
    if not auth.boleh(user["role"], "tolak_pengaduan"):
        raise ValueError("Hanya Admin yang dapat menolak pengaduan.")
    data = pengaduan.ambil_satu(id_pengaduan)
    pengaduan.cek_transisi(data["status"], "Ditolak")
    if alasan.strip() == "":
        raise ValueError("Alasan penolakan wajib diisi.")
    jalankan_transaksi([
        ("UPDATE pengaduan SET status = 'Ditolak' WHERE id_pengaduan = ?", (id_pengaduan,)),
        pengaduan.perintah_riwayat(id_pengaduan, user["id_user"], "Diajukan", "Ditolak", alasan.strip()),
    ])


def mulai_proses(id_pengaduan, user):
    data = pengaduan.ambil_satu(id_pengaduan)
    pengaduan.cek_transisi(data["status"], "Diproses")
    jalankan_transaksi([
        ("UPDATE pengaduan SET status = 'Diproses' WHERE id_pengaduan = ?", (id_pengaduan,)),
        pengaduan.perintah_riwayat(id_pengaduan, user["id_user"], "Ditugaskan", "Diproses", "Penanganan dimulai"),
    ])


def selesaikan(id_pengaduan, hasil_penanganan, user):
    data = pengaduan.ambil_satu(id_pengaduan)
    pengaduan.cek_transisi(data["status"], "Selesai")
    if hasil_penanganan.strip() == "":
        raise ValueError("Hasil penanganan wajib diisi.")
    jalankan_transaksi([
        ("UPDATE pengaduan SET status = 'Selesai' WHERE id_pengaduan = ?", (id_pengaduan,)),
        ("""UPDATE penugasan SET status_tugas = 'Selesai', tanggal_selesai = ?, hasil_penanganan = ?
            WHERE id_pengaduan = ? AND status_tugas = 'Aktif'""",
         (hari_ini(), hasil_penanganan.strip(), id_pengaduan)),
        pengaduan.perintah_riwayat(id_pengaduan, user["id_user"], "Diproses", "Selesai", hasil_penanganan.strip()),
    ])
