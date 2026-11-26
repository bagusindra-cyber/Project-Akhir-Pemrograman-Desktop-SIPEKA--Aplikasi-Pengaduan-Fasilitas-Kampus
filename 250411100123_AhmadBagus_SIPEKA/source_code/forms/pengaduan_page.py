from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QHBoxLayout, QLabel, QLineEdit,
                               QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from functions import auth, pengaduan
from forms.form_pengaduan import FormPengaduan


class PengaduanPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.daftar = []

        judul = QLabel("<h2>Data Pengaduan</h2>")

        self.input_cari = QLineEdit()
        self.input_cari.setPlaceholderText("Cari tiket, fasilitas, atau pelapor")
        self.pilih_status = QComboBox()
        self.pilih_status.addItems(["Semua", "Diajukan", "Diproses", "Selesai", "Ditolak"])
        tombol_cari = QPushButton("Cari")
        tombol_cari.clicked.connect(self.muat_data)
        self.input_cari.returnPressed.connect(self.muat_data)

        baris_cari = QHBoxLayout()
        baris_cari.addWidget(self.input_cari)
        baris_cari.addWidget(self.pilih_status)
        baris_cari.addWidget(tombol_cari)

        self.tabel = QTableWidget(0, 8)
        self.tabel.setHorizontalHeaderLabels(["No Tiket", "Tanggal", "Pelapor", "Fasilitas",
                                              "Kategori", "Lokasi", "Urgensi", "Status"])
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabel.horizontalHeader().setStretchLastSection(True)

        tombol_tambah = QPushButton("Tambah")
        tombol_ubah = QPushButton("Ubah")
        tombol_hapus = QPushButton("Hapus")
        tombol_tambah.clicked.connect(self.tambah)
        tombol_ubah.clicked.connect(self.ubah)
        tombol_hapus.clicked.connect(self.hapus)

        baris_tombol = QHBoxLayout()
        baris_tombol.addStretch()
        baris_tombol.addWidget(tombol_tambah)
        baris_tombol.addWidget(tombol_ubah)
        if auth.boleh(user["role"], "hapus_pengaduan"):
            baris_tombol.addWidget(tombol_hapus)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(baris_cari)
        layout.addWidget(self.tabel)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

    def muat_data(self):
        status = self.pilih_status.currentText()
        if status == "Semua":
            status = ""
        self.daftar = pengaduan.ambil_semua(self.input_cari.text(), status)
        self.tabel.setRowCount(len(self.daftar))
        for i, baris in enumerate(self.daftar):
            isi = [baris["no_tiket"], baris["tanggal_lapor"], baris["nama_pelapor"], baris["nama_fasilitas"],
                   baris["nama_kategori"], baris["lokasi"], baris["urgensi"], baris["status"]]
            for j, nilai in enumerate(isi):
                self.tabel.setItem(i, j, QTableWidgetItem(nilai))

    def baris_dipilih(self):
        nomor = self.tabel.currentRow()
        if nomor < 0:
            QMessageBox.information(self, "Informasi", "Pilih satu pengaduan pada tabel dulu.")
            return None
        return self.daftar[nomor]

    def tambah(self):
        form = FormPengaduan(self.user)
        if form.exec():
            self.muat_data()

    def ubah(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        form = FormPengaduan(self.user, baris["id_pengaduan"])
        if form.exec():
            self.muat_data()

    def hapus(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        jawaban = QMessageBox.question(self, "Konfirmasi", "Hapus pengaduan " + baris["no_tiket"] + "?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if jawaban == QMessageBox.StandardButton.Yes:
            pengaduan.hapus(baris["id_pengaduan"])
            self.muat_data()
