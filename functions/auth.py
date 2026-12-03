import hashlib
import secrets

from functions.db import jalankan

HAK_AKSES = {
    "admin": ["ubah_semua_pengaduan", "hapus_pengaduan", "tolak_pengaduan", "tugaskan",
              "kelola_master", "kelola_pengguna"],
    "operator": [],
}


def buat_hash(password):
    garam = secrets.token_hex(8)
    hasil = hashlib.sha256((garam + password).encode()).hexdigest()
    return garam + "$" + hasil


def cek_password(password, tersimpan):
    garam, hasil = tersimpan.split("$")
    return hashlib.sha256((garam + password).encode()).hexdigest() == hasil


def login(username, password):
    if username == "" or password == "":
        raise ValueError("Username dan password wajib diisi.")
    hasil = jalankan("SELECT * FROM users WHERE username = ?", (username,))
    if len(hasil) == 0 or not cek_password(password, hasil[0]["password_hash"]):
        raise ValueError("Username atau password salah.")
    user = hasil[0]
    if user["aktif"] == 0:
        raise ValueError("Akun ini nonaktif.")
    return {"id_user": user["id_user"], "nama": user["nama_lengkap"], "role": user["role"]}


def boleh(role, aksi):
    return aksi in HAK_AKSES[role]
