import sqlite3

from functions import auth
from functions.db import jalankan


def ambil_semua():
    return jalankan("SELECT id_user, username, nama_lengkap, role, aktif FROM users ORDER BY id_user")


def tambah(username, nama, password, role):
    if username.strip() == "" or nama.strip() == "":
        raise ValueError("Username dan nama lengkap wajib diisi.")
    if len(password) < 6:
        raise ValueError("Password minimal 6 karakter.")
    try:
        jalankan("INSERT INTO users (username, password_hash, nama_lengkap, role) VALUES (?, ?, ?, ?)",
                 (username.strip(), auth.buat_hash(password), nama.strip(), role))
    except sqlite3.IntegrityError:
        raise ValueError("Username sudah dipakai.")


def ubah(id_user, nama, role, user_login):
    if nama.strip() == "":
        raise ValueError("Nama lengkap wajib diisi.")
    if id_user == user_login["id_user"] and role != user_login["role"]:
        raise ValueError("Anda tidak dapat mengubah role akun Anda sendiri.")
    jalankan("UPDATE users SET nama_lengkap = ?, role = ? WHERE id_user = ?", (nama.strip(), role, id_user))


def reset_password(id_user, password_baru):
    if len(password_baru) < 6:
        raise ValueError("Password minimal 6 karakter.")
    jalankan("UPDATE users SET password_hash = ? WHERE id_user = ?", (auth.buat_hash(password_baru), id_user))


def ubah_aktif(id_user, aktif, user_login):
    if id_user == user_login["id_user"] and aktif == 0:
        raise ValueError("Akun yang sedang login tidak dapat menonaktifkan dirinya sendiri.")
    jalankan("UPDATE users SET aktif = ? WHERE id_user = ?", (aktif, id_user))


def hapus(id_user, user_login):
    if id_user == user_login["id_user"]:
        raise ValueError("Akun yang sedang login tidak dapat dihapus.")
    try:
        jalankan("DELETE FROM users WHERE id_user = ?", (id_user,))
    except sqlite3.IntegrityError:
        raise ValueError("Pengguna sudah punya catatan pengaduan, nonaktifkan saja.")
