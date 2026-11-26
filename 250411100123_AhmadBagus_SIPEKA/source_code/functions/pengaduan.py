from functions.db import jalankan

DASAR = """
SELECT p.id_pengaduan, p.no_tiket, p.tanggal_lapor, p.nama_pelapor, p.nama_fasilitas,
       k.nama_kategori, l.nama_gedung || ' ' || l.nama_ruang AS lokasi, p.urgensi, p.status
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


def ambil_semua(kata_kunci="", status=""):
    sql = DASAR + " WHERE (p.no_tiket LIKE ? OR p.nama_fasilitas LIKE ? OR p.nama_pelapor LIKE ?)"
    cari = "%" + kata_kunci + "%"
    data = [cari, cari, cari]
    if status != "":
        sql += " AND p.status = ?"
        data.append(status)
    sql += " ORDER BY p.id_pengaduan DESC"
    return jalankan(sql, data)


def ambil_satu(id_pengaduan):
    return jalankan("SELECT * FROM pengaduan WHERE id_pengaduan = ?", (id_pengaduan,))[0]


def tambah(data, id_user):
    cek_data(data)
    nomor = jalankan("SELECT COALESCE(MAX(id_pengaduan), 0) + 1 AS n FROM pengaduan")[0]["n"]
    tanggal = data["tanggal"]
    no_tiket = "PGD-" + tanggal[:4] + tanggal[5:7] + "-" + str(nomor).zfill(4)
    jalankan("""INSERT INTO pengaduan (no_tiket, tanggal_lapor, nama_pelapor, nama_fasilitas, deskripsi,
                urgensi, status, id_kategori, id_lokasi, id_user)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
             (no_tiket, tanggal, data["nama_pelapor"].strip(), data["nama_fasilitas"].strip(),
              data["deskripsi"].strip(), data["urgensi"], data["status"],
              data["id_kategori"], data["id_lokasi"], id_user))


def ubah(id_pengaduan, data):
    cek_data(data)
    jalankan("""UPDATE pengaduan SET tanggal_lapor = ?, nama_pelapor = ?, nama_fasilitas = ?, deskripsi = ?,
                urgensi = ?, status = ?, id_kategori = ?, id_lokasi = ? WHERE id_pengaduan = ?""",
             (data["tanggal"], data["nama_pelapor"].strip(), data["nama_fasilitas"].strip(),
              data["deskripsi"].strip(), data["urgensi"], data["status"],
              data["id_kategori"], data["id_lokasi"], id_pengaduan))


def hapus(id_pengaduan):
    jalankan("DELETE FROM pengaduan WHERE id_pengaduan = ?", (id_pengaduan,))


def ambil_lokasi():
    return jalankan("SELECT * FROM lokasi ORDER BY nama_gedung, nama_ruang")


def ringkasan():
    hasil = {"total": 0, "Diajukan": 0, "Diproses": 0, "Selesai": 0}
    for baris in jalankan("SELECT status, COUNT(*) AS jumlah FROM pengaduan GROUP BY status"):
        hasil["total"] += baris["jumlah"]
        if baris["status"] in hasil:
            hasil[baris["status"]] = baris["jumlah"]
    return hasil


def terbaru(batas=5):
    return jalankan(DASAR + " ORDER BY p.id_pengaduan DESC LIMIT ?", (batas,))
