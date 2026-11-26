import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from functions import auth, data_awal, db, kategori, pengaduan

db.LOKASI_DB = os.path.join(tempfile.mkdtemp(), "uji.db")
data_awal.siapkan_database()


def harus_error(fungsi, *argumen):
    try:
        fungsi(*argumen)
    except ValueError as e:
        return str(e)
    raise AssertionError("Seharusnya error")


data = {"tanggal": "2026-11-20", "nama_pelapor": "Uji", "nama_fasilitas": "Papan tulis",
        "deskripsi": "Retak", "urgensi": "Sedang", "status": "Diajukan", "id_kategori": 3, "id_lokasi": 1}

admin = auth.login("admin", "admin123")
operator = auth.login("operator", "operator123")
assert admin["role"] == "admin" and operator["role"] == "operator"
assert "salah" in harus_error(auth.login, "admin", "xxx")
assert "wajib" in harus_error(auth.login, "", "")
assert auth.boleh("admin", "hapus_pengaduan") and not auth.boleh("operator", "hapus_pengaduan")
tersimpan = db.jalankan("SELECT password_hash FROM users WHERE username = 'admin'")[0][0]
assert "admin123" not in tersimpan

assert len(pengaduan.ambil_semua()) == 5
assert len(pengaduan.ambil_semua("AC")) == 1
assert len(pengaduan.ambil_semua("", "Diajukan")) == 2
pengaduan.tambah(data, operator["id_user"])
assert len(pengaduan.ambil_semua()) == 6
baru = pengaduan.ambil_semua("Papan")[0]
assert baru["no_tiket"] == "PGD-202611-0006"
data["deskripsi"] = "Retak parah"
pengaduan.ubah(baru["id_pengaduan"], data)
assert pengaduan.ambil_satu(baru["id_pengaduan"])["deskripsi"] == "Retak parah"
data["nama_pelapor"] = " "
assert "wajib" in harus_error(pengaduan.tambah, data, 1)
pengaduan.hapus(baru["id_pengaduan"])
assert len(pengaduan.ambil_semua()) == 5
assert pengaduan.ringkasan()["total"] == 5

kategori.tambah("Jaringan")
assert "sudah ada" in harus_error(kategori.tambah, "Jaringan")
id_baru = [k for k in kategori.ambil_semua() if k["nama_kategori"] == "Jaringan"][0]["id_kategori"]
kategori.ubah(id_baru, "Jaringan WiFi")
kategori.hapus(id_baru)
assert "dipakai" in harus_error(kategori.hapus, 1)

print("SEMUA PENGUJIAN LOLOS")
