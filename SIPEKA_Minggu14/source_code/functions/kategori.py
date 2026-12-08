import sqlite3

from functions.db import jalankan


def ambil_semua():
    return jalankan("SELECT * FROM kategori_pengaduan ORDER BY nama_kategori")


def tambah(nama):
    if nama.strip() == "":
        raise ValueError("Nama kategori wajib diisi.")
    try:
        jalankan("INSERT INTO kategori_pengaduan (nama_kategori) VALUES (?)", (nama.strip(),))
    except sqlite3.IntegrityError:
        raise ValueError("Kategori tersebut sudah ada.")


def ubah(id_kategori, nama):
    if nama.strip() == "":
        raise ValueError("Nama kategori wajib diisi.")
    try:
        jalankan("UPDATE kategori_pengaduan SET nama_kategori = ? WHERE id_kategori = ?",
                 (nama.strip(), id_kategori))
    except sqlite3.IntegrityError:
        raise ValueError("Kategori tersebut sudah ada.")


def hapus(id_kategori):
    try:
        jalankan("DELETE FROM kategori_pengaduan WHERE id_kategori = ?", (id_kategori,))
    except sqlite3.IntegrityError:
        raise ValueError("Kategori masih dipakai pengaduan, tidak bisa dihapus.")
