from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QLabel, QMessageBox, QPushButton,
                               QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from functions import kategori, lokasi, petugas
from forms.form_isian import FormIsian


class TabMaster(QWidget):
    def __init__(self, modul, nama, daftar_label, daftar_kunci):
        super().__init__()
        self.modul = modul
        self.nama = nama
        self.daftar_label = daftar_label
        self.daftar_kunci = daftar_kunci
        self.punya_aktif = hasattr(modul, "ubah_aktif")
        self.daftar = []

        header = list(daftar_label)
        if self.punya_aktif:
            header.append("Status")
        self.tabel = QTableWidget(0, len(header))
        self.tabel.setHorizontalHeaderLabels(header)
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
        if self.punya_aktif:
            tombol_aktif = QPushButton("Aktif / Nonaktif")
            tombol_aktif.clicked.connect(self.ganti_aktif)
            baris_tombol.addWidget(tombol_aktif)
        baris_tombol.addWidget(tombol_tambah)
        baris_tombol.addWidget(tombol_ubah)
        baris_tombol.addWidget(tombol_hapus)

        layout = QVBoxLayout()
        layout.addWidget(self.tabel)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

    def muat_data(self):
        self.daftar = self.modul.ambil_semua()
        self.tabel.setRowCount(len(self.daftar))
        for i, baris in enumerate(self.daftar):
            isi = [baris[kunci] or "" for kunci in self.daftar_kunci]
            if self.punya_aktif:
                isi.append("Aktif" if baris["aktif"] == 1 else "Nonaktif")
            for j, nilai in enumerate(isi):
                self.tabel.setItem(i, j, QTableWidgetItem(str(nilai)))

    def baris_dipilih(self):
        nomor = self.tabel.currentRow()
        if nomor < 0:
            QMessageBox.information(self, "Informasi", "Pilih satu data pada tabel dulu.")
            return None
        return self.daftar[nomor]

    def jalankan_aksi(self, fungsi, *argumen):
        try:
            fungsi(*argumen)
        except ValueError as e:
            QMessageBox.warning(self, "Tidak dapat diproses", str(e))
        self.muat_data()

    def tambah(self):
        form = FormIsian("Tambah " + self.nama, self.daftar_label)
        if form.exec():
            self.jalankan_aksi(self.modul.tambah, *form.hasil())

    def ubah(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        nilai_awal = [baris[kunci] for kunci in self.daftar_kunci]
        form = FormIsian("Ubah " + self.nama, self.daftar_label, nilai_awal)
        if form.exec():
            self.jalankan_aksi(self.modul.ubah, baris[0], *form.hasil())

    def hapus(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        jawaban = QMessageBox.question(self, "Konfirmasi", "Hapus data " + self.nama.lower() + " ini?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if jawaban == QMessageBox.StandardButton.Yes:
            self.jalankan_aksi(self.modul.hapus, baris[0])

    def ganti_aktif(self):
        baris = self.baris_dipilih()
        if baris is not None:
            self.jalankan_aksi(self.modul.ubah_aktif, baris[0], 1 - baris["aktif"])


class MasterPage(QWidget):
    def __init__(self):
        super().__init__()
        judul = QLabel("<h2>Master Data (khusus Admin)</h2>")

        self.daftar_tab = [
            TabMaster(kategori, "Kategori", ["Nama kategori"], ["nama_kategori"]),
            TabMaster(lokasi, "Lokasi", ["Gedung", "Ruang"], ["nama_gedung", "nama_ruang"]),
            TabMaster(petugas, "Petugas", ["Nama petugas", "Bidang", "No. telp"],
                      ["nama_petugas", "bidang", "no_telp"]),
        ]
        tab = QTabWidget()
        for nama, halaman in zip(["Kategori", "Lokasi", "Petugas"], self.daftar_tab):
            tab.addTab(halaman, nama)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addWidget(tab)
        self.setLayout(layout)

    def muat_data(self):
        for halaman in self.daftar_tab:
            halaman.muat_data()
