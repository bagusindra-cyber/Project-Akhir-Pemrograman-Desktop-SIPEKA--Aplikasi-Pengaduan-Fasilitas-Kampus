import sqlite3

from functions.db import jalankan


def ambil_semua():
    return jalankan("SELECT * FROM petugas ORDER BY nama_petugas")


def tambah(nama, bidang, no_telp):
    if nama.strip() == "":
        raise ValueError("Nama petugas wajib diisi.")
    jalankan("INSERT INTO petugas (nama_petugas, bidang, no_telp) VALUES (?, ?, ?)",
             (nama.strip(), bidang.strip(), no_telp.strip()))


def ubah(id_petugas, nama, bidang, no_telp):
    if nama.strip() == "":
        raise ValueError("Nama petugas wajib diisi.")
    jalankan("UPDATE petugas SET nama_petugas = ?, bidang = ?, no_telp = ? WHERE id_petugas = ?",
             (nama.strip(), bidang.strip(), no_telp.strip(), id_petugas))


def ubah_aktif(id_petugas, aktif):
    jalankan("UPDATE petugas SET aktif = ? WHERE id_petugas = ?", (aktif, id_petugas))


def hapus(id_petugas):
    try:
        jalankan("DELETE FROM petugas WHERE id_petugas = ?", (id_petugas,))
    except sqlite3.IntegrityError:
        raise ValueError("Petugas sudah pernah menerima tugas, nonaktifkan saja.")
