import sqlite3

from functions.db import jalankan


def ambil_semua():
    return jalankan("SELECT * FROM lokasi ORDER BY nama_gedung, nama_ruang")


def cek(gedung, ruang):
    if gedung.strip() == "" or ruang.strip() == "":
        raise ValueError("Nama gedung dan nama ruang wajib diisi.")


def tambah(gedung, ruang):
    cek(gedung, ruang)
    try:
        jalankan("INSERT INTO lokasi (nama_gedung, nama_ruang) VALUES (?, ?)", (gedung.strip(), ruang.strip()))
    except sqlite3.IntegrityError:
        raise ValueError("Lokasi tersebut sudah ada.")


def ubah(id_lokasi, gedung, ruang):
    cek(gedung, ruang)
    try:
        jalankan("UPDATE lokasi SET nama_gedung = ?, nama_ruang = ? WHERE id_lokasi = ?",
                 (gedung.strip(), ruang.strip(), id_lokasi))
    except sqlite3.IntegrityError:
        raise ValueError("Lokasi tersebut sudah ada.")


def hapus(id_lokasi):
    try:
        jalankan("DELETE FROM lokasi WHERE id_lokasi = ?", (id_lokasi,))
    except sqlite3.IntegrityError:
        raise ValueError("Lokasi masih dipakai pengaduan, tidak bisa dihapus.")
