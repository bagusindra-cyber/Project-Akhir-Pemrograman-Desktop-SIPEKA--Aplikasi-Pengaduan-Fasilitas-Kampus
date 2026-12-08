from PySide6.QtWidgets import (QAbstractItemView, QDialog, QFormLayout, QLabel, QPushButton,
                               QTableWidget, QTableWidgetItem, QVBoxLayout)

from functions import pengaduan


class FormDetail(QDialog):
    def __init__(self, id_pengaduan):
        super().__init__()
        data = pengaduan.ambil_detail(id_pengaduan)
        self.setWindowTitle("Detail " + data["no_tiket"])
        self.setMinimumSize(640, 520)

        form = QFormLayout()
        form.addRow("No Tiket:", QLabel(data["no_tiket"]))
        form.addRow("Tanggal lapor:", QLabel(data["tanggal_lapor"]))
        form.addRow("Pelapor:", QLabel(data["nama_pelapor"]))
        form.addRow("Fasilitas:", QLabel(data["nama_fasilitas"]))
        form.addRow("Kategori:", QLabel(data["nama_kategori"]))
        form.addRow("Lokasi:", QLabel(data["lokasi"]))
        form.addRow("Urgensi:", QLabel(data["urgensi"]))
        form.addRow("Status:", QLabel(data["status"]))
        form.addRow("Deskripsi:", QLabel(data["deskripsi"]))

        daftar_tugas = pengaduan.ambil_penugasan(id_pengaduan)
        if len(daftar_tugas) > 0:
            tugas = daftar_tugas[0]
            form.addRow("Petugas:", QLabel(tugas["nama_petugas"]))
            form.addRow("Target selesai:", QLabel(tugas["target_selesai"]))
            form.addRow("Tanggal selesai:", QLabel(tugas["tanggal_selesai"] or "-"))
            form.addRow("Hasil penanganan:", QLabel(tugas["hasil_penanganan"] or "-"))

        riwayat = pengaduan.ambil_riwayat(id_pengaduan)
        tabel = QTableWidget(len(riwayat), 5)
        tabel.setHorizontalHeaderLabels(["Waktu", "Dari", "Ke", "Oleh", "Catatan"])
        tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabel.horizontalHeader().setStretchLastSection(True)
        for i, baris in enumerate(riwayat):
            isi = [baris["waktu"], baris["status_lama"] or "-", baris["status_baru"],
                   baris["nama_lengkap"], baris["catatan"] or ""]
            for j, nilai in enumerate(isi):
                tabel.setItem(i, j, QTableWidgetItem(nilai))

        tombol_tutup = QPushButton("Tutup")
        tombol_tutup.clicked.connect(self.accept)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(QLabel("<b>Riwayat Status</b>"))
        layout.addWidget(tabel)
        layout.addWidget(tombol_tutup)
        self.setLayout(layout)
