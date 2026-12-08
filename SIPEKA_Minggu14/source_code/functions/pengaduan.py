from functions import auth
from functions.db import jalankan, jalankan_transaksi

STATUS_AKTIF = ("Diajukan", "Ditugaskan", "Diproses")

TRANSISI = {
    "Diajukan": ["Ditugaskan", "Ditolak"],
    "Ditugaskan": ["Diproses"],
    "Diproses": ["Selesai"],
    "Selesai": [],
    "Ditolak": [],
}

DASAR = """
SELECT p.id_pengaduan, p.no_tiket, p.tanggal_lapor, p.nama_pelapor, p.nama_fasilitas,
       k.nama_kategori, l.nama_gedung || ' ' || l.nama_ruang AS lokasi, p.urgensi, p.status, p.deskripsi
FROM pengaduan p
JOIN kategori_pengaduan k ON k.id_kategori = p.id_kategori
JOIN lokasi l ON l.id_lokasi = p.id_lokasi
"""


def cek_data(data):
    if data["nama_pelapor"].strip() == "":
        raise ValueError("Nama pelapor wajib diisi.")
    if data["nama_fasilitas"].strip() == "":
        raise ValueError("Nama fasilitas wajib diisi.")
    if data["deskripsi"].strip() == "":
        raise ValueError("Deskripsi wajib diisi.")


def cek_transisi(status_lama, status_baru):
    if status_baru not in TRANSISI[status_lama]:
        raise ValueError("Status tidak boleh berubah dari " + status_lama + " ke " + status_baru + ".")


def cek_duplikat(data, kecuali_id=0):
    hasil = jalankan("""SELECT COUNT(*) AS n FROM pengaduan
                        WHERE LOWER(nama_fasilitas) = ? AND id_lokasi = ? AND id_kategori = ?
                        AND status IN ('Diajukan', 'Ditugaskan', 'Diproses') AND id_pengaduan <> ?""",
                     (data["nama_fasilitas"].strip().lower(), data["id_lokasi"], data["id_kategori"], kecuali_id))
    return hasil[0]["n"] > 0


def perintah_riwayat(id_pengaduan, id_user, status_lama, status_baru, catatan):
    return ("INSERT INTO riwayat_status (id_pengaduan, id_user, status_lama, status_baru, catatan) "
            "VALUES (?, ?, ?, ?, ?)", (id_pengaduan, id_user, status_lama, status_baru, catatan))


def buat_no_tiket(tanggal):
    awalan = "PGD-" + tanggal[:4] + tanggal[5:7] + "-"
    terakhir = jalankan("SELECT MAX(no_tiket) AS t FROM pengaduan WHERE no_tiket LIKE ?", (awalan + "%",))[0]["t"]
    urut = 1 if terakhir is None else int(terakhir[-4:]) + 1
    return awalan + str(urut).zfill(4)


def ambil_semua(kata_kunci="", status="", id_kategori=0, tgl_awal="", tgl_akhir=""):
    sql = DASAR + " WHERE (p.no_tiket LIKE ? OR p.nama_fasilitas LIKE ? OR p.nama_pelapor LIKE ?)"
    cari = "%" + kata_kunci + "%"
    data = [cari, cari, cari]
    if status != "":
        sql += " AND p.status = ?"
        data.append(status)
    if id_kategori:
        sql += " AND p.id_kategori = ?"
        data.append(id_kategori)
    if tgl_awal != "":
        sql += " AND p.tanggal_lapor >= ?"
        data.append(tgl_awal)
    if tgl_akhir != "":
        sql += " AND p.tanggal_lapor <= ?"
        data.append(tgl_akhir)
    sql += " ORDER BY p.tanggal_lapor DESC, p.id_pengaduan DESC"
    return jalankan(sql, data)


def ambil_satu(id_pengaduan):
    hasil = jalankan("SELECT * FROM pengaduan WHERE id_pengaduan = ?", (id_pengaduan,))
    if len(hasil) == 0:
        raise ValueError("Pengaduan tidak ditemukan.")
    return hasil[0]


def tambah(data, user):
    cek_data(data)
    if cek_duplikat(data):
        raise ValueError("Sudah ada pengaduan aktif untuk fasilitas, lokasi, dan kategori yang sama.")
    no_tiket = buat_no_tiket(data["tanggal"])
    id_baru = jalankan("SELECT COALESCE(MAX(id_pengaduan), 0) + 1 AS n FROM pengaduan")[0]["n"]
    jalankan_transaksi([
        ("""INSERT INTO pengaduan (id_pengaduan, no_tiket, tanggal_lapor, nama_pelapor, nama_fasilitas,
            deskripsi, urgensi, status, id_kategori, id_lokasi, id_user)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Diajukan', ?, ?, ?)""",
         (id_baru, no_tiket, data["tanggal"], data["nama_pelapor"].strip(), data["nama_fasilitas"].strip(),
          data["deskripsi"].strip(), data["urgensi"], data["id_kategori"], data["id_lokasi"], user["id_user"])),
        perintah_riwayat(id_baru, user["id_user"], None, "Diajukan", "Pengaduan dicatat"),
    ])
    return no_tiket


def ubah(id_pengaduan, data, user):
    lama = ambil_satu(id_pengaduan)
    boleh_semua = auth.boleh(user["role"], "ubah_semua_pengaduan")
    if not boleh_semua and lama["id_user"] != user["id_user"]:
        raise ValueError("Operator hanya dapat mengubah pengaduan yang dicatatnya sendiri.")
    if lama["status"] != "Diajukan":
        raise ValueError("Pengaduan hanya dapat diubah saat berstatus Diajukan.")
    cek_data(data)
    if cek_duplikat(data, id_pengaduan):
        raise ValueError("Sudah ada pengaduan aktif untuk fasilitas, lokasi, dan kategori yang sama.")
    jalankan("""UPDATE pengaduan SET tanggal_lapor = ?, nama_pelapor = ?, nama_fasilitas = ?, deskripsi = ?,
                urgensi = ?, id_kategori = ?, id_lokasi = ? WHERE id_pengaduan = ?""",
             (data["tanggal"], data["nama_pelapor"].strip(), data["nama_fasilitas"].strip(),
              data["deskripsi"].strip(), data["urgensi"], data["id_kategori"], data["id_lokasi"], id_pengaduan))


def hapus(id_pengaduan, user):
    if not auth.boleh(user["role"], "hapus_pengaduan"):
        raise ValueError("Hanya Admin yang dapat menghapus pengaduan.")
    lama = ambil_satu(id_pengaduan)
    if lama["status"] not in ("Diajukan", "Ditolak"):
        raise ValueError("Hanya pengaduan berstatus Diajukan atau Ditolak yang dapat dihapus.")
    jalankan_transaksi([
        ("DELETE FROM riwayat_status WHERE id_pengaduan = ?", (id_pengaduan,)),
        ("DELETE FROM penugasan WHERE id_pengaduan = ?", (id_pengaduan,)),
        ("DELETE FROM pengaduan WHERE id_pengaduan = ?", (id_pengaduan,)),
    ])


def ambil_detail(id_pengaduan):
    hasil = jalankan(DASAR + " WHERE p.id_pengaduan = ?", (id_pengaduan,))
    if len(hasil) == 0:
        raise ValueError("Pengaduan tidak ditemukan.")
    return hasil[0]


def ambil_riwayat(id_pengaduan):
    return jalankan("""SELECT r.waktu, r.status_lama, r.status_baru, u.nama_lengkap, r.catatan
                       FROM riwayat_status r JOIN users u ON u.id_user = r.id_user
                       WHERE r.id_pengaduan = ? ORDER BY r.id_riwayat""", (id_pengaduan,))


def ambil_penugasan(id_pengaduan):
    return jalankan("""SELECT t.*, pt.nama_petugas FROM penugasan t
                       JOIN petugas pt ON pt.id_petugas = t.id_petugas
                       WHERE t.id_pengaduan = ? ORDER BY t.id_penugasan DESC""", (id_pengaduan,))


def ringkasan():
    hasil = {"total": 0, "Diajukan": 0, "proses": 0, "Selesai": 0}
    for baris in jalankan("SELECT status, COUNT(*) AS jumlah FROM pengaduan GROUP BY status"):
        hasil["total"] += baris["jumlah"]
        if baris["status"] in ("Ditugaskan", "Diproses"):
            hasil["proses"] += baris["jumlah"]
        elif baris["status"] in hasil:
            hasil[baris["status"]] = baris["jumlah"]
    return hasil


def terbaru(batas=5):
    return jalankan(DASAR + " ORDER BY p.tanggal_lapor DESC, p.id_pengaduan DESC LIMIT ?", (batas,))
