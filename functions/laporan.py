import csv

from functions.db import jalankan


def rapikan(hasil):
    baris = []
    for b in hasil:
        baris.append(["-" if nilai is None else nilai for nilai in b])
    return baris


def rekap_per_status(awal, akhir):
    hasil = jalankan("""SELECT status, COUNT(*) FROM pengaduan
                        WHERE tanggal_lapor BETWEEN ? AND ? GROUP BY status ORDER BY COUNT(*) DESC""",
                     (awal, akhir))
    return ["Status", "Jumlah"], rapikan(hasil)


def rekap_per_kategori(awal, akhir):
    hasil = jalankan("""SELECT k.nama_kategori, COUNT(p.id_pengaduan),
                               COALESCE(SUM(CASE WHEN p.status = 'Selesai' THEN 1 ELSE 0 END), 0)
                        FROM kategori_pengaduan k
                        LEFT JOIN pengaduan p ON p.id_kategori = k.id_kategori
                             AND p.tanggal_lapor BETWEEN ? AND ?
                        GROUP BY k.id_kategori ORDER BY COUNT(p.id_pengaduan) DESC, k.nama_kategori""",
                     (awal, akhir))
    return ["Kategori", "Total", "Selesai"], rapikan(hasil)


def rekap_per_bulan(awal, akhir):
    hasil = jalankan("""SELECT SUBSTR(tanggal_lapor, 1, 7), COUNT(*),
                               SUM(CASE WHEN status = 'Selesai' THEN 1 ELSE 0 END)
                        FROM pengaduan WHERE tanggal_lapor BETWEEN ? AND ?
                        GROUP BY SUBSTR(tanggal_lapor, 1, 7) ORDER BY 1""", (awal, akhir))
    return ["Bulan", "Total", "Selesai"], rapikan(hasil)


def kinerja_petugas(awal, akhir):
    hasil = jalankan("""SELECT pt.nama_petugas, COUNT(t.id_penugasan),
                               COALESCE(SUM(CASE WHEN t.status_tugas = 'Selesai' THEN 1 ELSE 0 END), 0),
                               COALESCE(SUM(CASE WHEN t.status_tugas = 'Aktif' THEN 1 ELSE 0 END), 0),
                               ROUND(AVG(CASE WHEN t.status_tugas = 'Selesai'
                                         THEN julianday(t.tanggal_selesai) - julianday(t.tanggal_tugas) END), 1)
                        FROM petugas pt
                        LEFT JOIN penugasan t ON t.id_petugas = pt.id_petugas
                             AND t.tanggal_tugas BETWEEN ? AND ?
                        GROUP BY pt.id_petugas ORDER BY pt.nama_petugas""", (awal, akhir))
    return ["Petugas", "Total Tugas", "Selesai", "Aktif", "Rata-rata Hari"], rapikan(hasil)


def riwayat_penyelesaian(awal, akhir):
    hasil = jalankan("""SELECT p.no_tiket, p.nama_fasilitas, pt.nama_petugas, t.tanggal_tugas, t.tanggal_selesai,
                               CAST(julianday(t.tanggal_selesai) - julianday(t.tanggal_tugas) AS INTEGER),
                               t.hasil_penanganan
                        FROM penugasan t
                        JOIN pengaduan p ON p.id_pengaduan = t.id_pengaduan
                        JOIN petugas pt ON pt.id_petugas = t.id_petugas
                        WHERE t.status_tugas = 'Selesai' AND t.tanggal_selesai BETWEEN ? AND ?
                        ORDER BY t.tanggal_selesai DESC""", (awal, akhir))
    return ["No Tiket", "Fasilitas", "Petugas", "Tgl Tugas", "Tgl Selesai", "Durasi (hari)", "Hasil"], rapikan(hasil)


JENIS_LAPORAN = {
    "Rekap per status": rekap_per_status,
    "Rekap per kategori": rekap_per_kategori,
    "Rekap per bulan": rekap_per_bulan,
    "Kinerja petugas": kinerja_petugas,
    "Riwayat penyelesaian": riwayat_penyelesaian,
}


def ambil_laporan(jenis, awal, akhir):
    return JENIS_LAPORAN[jenis](awal, akhir)


def ekspor_csv(nama_file, kolom, baris):
    with open(nama_file, "w", newline="", encoding="utf-8-sig") as berkas:
        penulis = csv.writer(berkas)
        penulis.writerow(kolom)
        penulis.writerows(baris)
