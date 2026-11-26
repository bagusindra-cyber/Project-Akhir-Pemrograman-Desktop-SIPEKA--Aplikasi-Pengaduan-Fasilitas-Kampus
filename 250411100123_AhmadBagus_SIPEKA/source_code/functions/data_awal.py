from functions import auth
from functions.db import buat_tabel, jalankan


def siapkan_database():
    buat_tabel()
    if len(jalankan("SELECT * FROM users")) > 0:
        return

    jalankan("INSERT INTO users (username, password_hash, nama_lengkap, role) VALUES (?, ?, ?, ?)",
             ("admin", auth.buat_hash("admin123"), "Administrator", "admin"))
    jalankan("INSERT INTO users (username, password_hash, nama_lengkap, role) VALUES (?, ?, ?, ?)",
             ("operator", auth.buat_hash("operator123"), "Operator Layanan", "operator"))

    for nama in ["Listrik", "AC / Pendingin", "Mebel", "Sanitasi", "Elektronik"]:
        jalankan("INSERT INTO kategori_pengaduan (nama_kategori) VALUES (?)", (nama,))

    for gedung, ruang in [("Gedung A", "R.201"), ("Gedung B", "R.102"),
                          ("Gedung B", "R.105"), ("Gedung C", "Toilet Lt.1")]:
        jalankan("INSERT INTO lokasi (nama_gedung, nama_ruang) VALUES (?, ?)", (gedung, ruang))

    contoh = [
        ("PGD-202611-0001", "2026-11-05", "Budi", "Keran bocor", "Keran menetes terus.", "Rendah", "Selesai", 4, 4, 1),
        ("PGD-202611-0002", "2026-11-08", "Sari", "Lampu mati", "Lampu kelas padam.", "Sedang", "Diproses", 1, 1, 2),
        ("PGD-202611-0003", "2026-11-09", "Dika", "Proyektor", "Gambar tidak muncul.", "Sedang", "Diajukan", 5, 3, 2),
        ("PGD-202611-0004", "2026-11-10", "Rina", "AC rusak", "AC tidak dingin.", "Tinggi", "Diajukan", 2, 2, 2),
        ("PGD-202611-0005", "2026-11-11", "Andi", "Kursi patah", "Dua kursi patah.", "Rendah", "Ditolak", 3, 2, 1),
    ]
    for baris in contoh:
        jalankan("""INSERT INTO pengaduan (no_tiket, tanggal_lapor, nama_pelapor, nama_fasilitas,
                    deskripsi, urgensi, status, id_kategori, id_lokasi, id_user)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", baris)
