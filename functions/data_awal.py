from functions import auth
from functions.db import buat_tabel, jalankan

CONTOH = [
    ("PGD-202610-0001", "2026-10-20", "Budi", "Keran bocor", "Keran menetes terus.", "Rendah", "Selesai", 4, 4, 1, 3, "2026-10-23", "Keran diganti baru."),
    ("PGD-202610-0002", "2026-10-28", "Sari", "Lampu mati", "Lampu kelas padam.", "Sedang", "Selesai", 1, 1, 2, 1, "2026-10-30", "Lampu diganti."),
    ("PGD-202611-0001", "2026-11-05", "Dika", "Proyektor", "Gambar tidak muncul.", "Sedang", "Selesai", 5, 3, 2, 1, "2026-11-09", "Kabel HDMI diganti."),
    ("PGD-202611-0002", "2026-11-10", "Rina", "AC rusak", "AC tidak dingin.", "Tinggi", "Diproses", 2, 2, 2, 2, None, None),
    ("PGD-202611-0003", "2026-11-18", "Andi", "Kursi patah", "Dua kursi patah.", "Rendah", "Ditugaskan", 3, 2, 1, 3, None, None),
    ("PGD-202611-0004", "2026-11-25", "Tono", "Stop kontak", "Stop kontak korslet.", "Tinggi", "Ditolak", 1, 1, 1, None, None, None),
    ("PGD-202612-0001", "2026-12-01", "Wawan", "Papan tulis", "Papan tulis retak.", "Sedang", "Diajukan", 3, 3, 2, None, None, None),
    ("PGD-202612-0002", "2026-12-02", "Lia", "AC bocor", "AC meneteskan air.", "Sedang", "Diajukan", 2, 1, 2, None, None, None),
]


def siapkan_database():
    buat_tabel()
    if len(jalankan("SELECT * FROM users")) > 0:
        return

    for username, password, nama, role, aktif in [("admin", "admin123", "Administrator", "admin", 1),
                                                   ("operator", "operator123", "Operator Layanan", "operator", 1),
                                                   ("operator2", "operator123", "Operator Sarpras", "operator", 0)]:
        jalankan("INSERT INTO users (username, password_hash, nama_lengkap, role, aktif) VALUES (?, ?, ?, ?, ?)",
                 (username, auth.buat_hash(password), nama, role, aktif))

    for nama in ["Listrik", "AC / Pendingin", "Mebel", "Sanitasi", "Elektronik"]:
        jalankan("INSERT INTO kategori_pengaduan (nama_kategori) VALUES (?)", (nama,))

    for gedung, ruang in [("Gedung A", "R.201"), ("Gedung B", "R.102"), ("Gedung B", "R.105"),
                          ("Gedung C", "Toilet Lt.1")]:
        jalankan("INSERT INTO lokasi (nama_gedung, nama_ruang) VALUES (?, ?)", (gedung, ruang))

    for nama, bidang, telp in [("Budi Santoso", "Listrik dan Elektronik", "081234567801"),
                               ("Siti Aminah", "AC / Pendingin", "081234567802"),
                               ("Joko Widodo", "Mebel dan Sanitasi", "081234567803")]:
        jalankan("INSERT INTO petugas (nama_petugas, bidang, no_telp) VALUES (?, ?, ?)", (nama, bidang, telp))

    for nomor, baris in enumerate(CONTOH, 1):
        tiket, tanggal, pelapor, fasilitas, deskripsi, urgensi, status, kat, lok, uid, petugas, selesai, hasil = baris
        jalankan("""INSERT INTO pengaduan (id_pengaduan, no_tiket, tanggal_lapor, nama_pelapor, nama_fasilitas,
                    deskripsi, urgensi, status, id_kategori, id_lokasi, id_user)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                 (nomor, tiket, tanggal, pelapor, fasilitas, deskripsi, urgensi, status, kat, lok, uid))
        riwayat = [(None, "Diajukan", "Pengaduan dicatat", uid)]
        if status == "Ditolak":
            riwayat.append(("Diajukan", "Ditolak", "Laporan ganda, sudah ditangani.", 1))
        if petugas is not None:
            target = selesai if selesai is not None else "2026-12-31"
            jalankan("""INSERT INTO penugasan (id_pengaduan, id_petugas, ditugaskan_oleh, tanggal_tugas,
                        target_selesai, tanggal_selesai, hasil_penanganan, status_tugas)
                        VALUES (?, ?, 1, ?, ?, ?, ?, ?)""",
                     (nomor, petugas, tanggal, target, selesai, hasil, "Selesai" if status == "Selesai" else "Aktif"))
            riwayat.append(("Diajukan", "Ditugaskan", "Petugas ditetapkan", 1))
        if status in ("Diproses", "Selesai"):
            riwayat.append(("Ditugaskan", "Diproses", "Penanganan dimulai", 1))
        if status == "Selesai":
            riwayat.append(("Diproses", "Selesai", hasil, 1))
        for lama, baru, catatan, pengguna in riwayat:
            jalankan("""INSERT INTO riwayat_status (id_pengaduan, id_user, status_lama, status_baru, catatan)
                        VALUES (?, ?, ?, ?, ?)""", (nomor, pengguna, lama, baru, catatan))
