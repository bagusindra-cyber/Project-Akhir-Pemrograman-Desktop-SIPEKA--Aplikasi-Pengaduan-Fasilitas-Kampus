import os
import sqlite3

FOLDER = os.path.dirname(os.path.abspath(__file__))
LOKASI_DB = os.path.join(FOLDER, "..", "..", "database", "sipeka.db")


def koneksi():
    os.makedirs(os.path.dirname(LOKASI_DB), exist_ok=True)
    conn = sqlite3.connect(LOKASI_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def jalankan(sql, data=()):
    conn = koneksi()
    try:
        hasil = conn.execute(sql, data).fetchall()
        conn.commit()
        return hasil
    finally:
        conn.close()


def jalankan_transaksi(daftar_perintah):
    conn = koneksi()
    try:
        for sql, data in daftar_perintah:
            conn.execute(sql, data)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def buat_tabel():
    conn = koneksi()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id_user       INTEGER PRIMARY KEY AUTOINCREMENT,
        username      TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        nama_lengkap  TEXT NOT NULL,
        role          TEXT NOT NULL CHECK (role IN ('admin', 'operator')),
        aktif         INTEGER NOT NULL DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS kategori_pengaduan (
        id_kategori   INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_kategori TEXT NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS lokasi (
        id_lokasi   INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_gedung TEXT NOT NULL,
        nama_ruang  TEXT NOT NULL,
        UNIQUE (nama_gedung, nama_ruang)
    );
    CREATE TABLE IF NOT EXISTS petugas (
        id_petugas   INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_petugas TEXT NOT NULL,
        bidang       TEXT,
        no_telp      TEXT,
        aktif        INTEGER NOT NULL DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS pengaduan (
        id_pengaduan   INTEGER PRIMARY KEY AUTOINCREMENT,
        no_tiket       TEXT NOT NULL UNIQUE,
        tanggal_lapor  TEXT NOT NULL,
        nama_pelapor   TEXT NOT NULL,
        nama_fasilitas TEXT NOT NULL,
        deskripsi      TEXT NOT NULL,
        urgensi        TEXT NOT NULL CHECK (urgensi IN ('Rendah', 'Sedang', 'Tinggi')),
        status         TEXT NOT NULL DEFAULT 'Diajukan'
                       CHECK (status IN ('Diajukan', 'Ditugaskan', 'Diproses', 'Selesai', 'Ditolak')),
        id_kategori    INTEGER NOT NULL REFERENCES kategori_pengaduan(id_kategori),
        id_lokasi      INTEGER NOT NULL REFERENCES lokasi(id_lokasi),
        id_user        INTEGER NOT NULL REFERENCES users(id_user)
    );
    CREATE TABLE IF NOT EXISTS penugasan (
        id_penugasan     INTEGER PRIMARY KEY AUTOINCREMENT,
        id_pengaduan     INTEGER NOT NULL REFERENCES pengaduan(id_pengaduan),
        id_petugas       INTEGER NOT NULL REFERENCES petugas(id_petugas),
        ditugaskan_oleh  INTEGER NOT NULL REFERENCES users(id_user),
        tanggal_tugas    TEXT NOT NULL,
        target_selesai   TEXT NOT NULL,
        tanggal_selesai  TEXT,
        hasil_penanganan TEXT,
        status_tugas     TEXT NOT NULL DEFAULT 'Aktif'
                         CHECK (status_tugas IN ('Aktif', 'Selesai', 'Dibatalkan'))
    );
    CREATE TABLE IF NOT EXISTS riwayat_status (
        id_riwayat   INTEGER PRIMARY KEY AUTOINCREMENT,
        id_pengaduan INTEGER NOT NULL REFERENCES pengaduan(id_pengaduan),
        id_user      INTEGER NOT NULL REFERENCES users(id_user),
        status_lama  TEXT,
        status_baru  TEXT NOT NULL,
        catatan      TEXT,
        waktu        TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
    );
    """)
    conn.close()
