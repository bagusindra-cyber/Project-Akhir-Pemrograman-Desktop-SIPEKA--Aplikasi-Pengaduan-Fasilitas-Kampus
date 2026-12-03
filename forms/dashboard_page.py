from PySide6.QtWidgets import (QAbstractItemView, QGridLayout, QGroupBox, QLabel,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from functions import pengaduan


class DashboardPage(QWidget):
    def __init__(self, user):
        super().__init__()

        judul = QLabel("<h2>Dashboard</h2>Selamat datang, " + user["nama"] + " (" + user["role"] + ")")

        self.angka = {}
        kartu = QGridLayout()
        daftar_kartu = [("total", "Total Pengaduan"), ("Diajukan", "Diajukan"),
                        ("proses", "Ditugaskan / Diproses"), ("Selesai", "Selesai")]
        for kolom, (kunci, nama) in enumerate(daftar_kartu):
            kotak = QGroupBox(nama)
            isi = QVBoxLayout()
            label = QLabel("0")
            label.setStyleSheet("font-size: 28px; font-weight: bold")
            isi.addWidget(label)
            kotak.setLayout(isi)
            kartu.addWidget(kotak, 0, kolom)
            self.angka[kunci] = label

        self.tabel = QTableWidget(0, 4)
        self.tabel.setHorizontalHeaderLabels(["No Tiket", "Fasilitas", "Lokasi", "Status"])
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.horizontalHeader().setStretchLastSection(True)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(kartu)
        layout.addWidget(QLabel("<b>5 Pengaduan Terbaru</b>"))
        layout.addWidget(self.tabel)
        self.setLayout(layout)

    def muat_data(self):
        ringkasan = pengaduan.ringkasan()
        for kunci, label in self.angka.items():
            label.setText(str(ringkasan[kunci]))

        data = pengaduan.terbaru()
        self.tabel.setRowCount(len(data))
        for i, baris in enumerate(data):
            isi = [baris["no_tiket"], baris["nama_fasilitas"], baris["lokasi"], baris["status"]]
            for j, nilai in enumerate(isi):
                self.tabel.setItem(i, j, QTableWidgetItem(nilai))
