from PySide6.QtCore import QDate
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QDateEdit, QDialog, QFormLayout, QHBoxLayout,
                               QInputDialog, QLabel, QMessageBox, QPushButton, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from functions import pengaduan, penugasan


class FormTugas(QDialog):
    def __init__(self, user, baris):
        super().__init__()
        self.user = user
        self.id_pengaduan = baris["id_pengaduan"]
        self.setWindowTitle("Tugaskan Petugas - " + baris["no_tiket"])
        self.setMinimumWidth(400)

        self.pilih_petugas = QComboBox()
        for p in penugasan.ambil_petugas_dengan_beban():
            teks = p["nama_petugas"] + " (" + (p["bidang"] or "-") + ") - beban " + str(p["beban"]) + "/3"
            self.pilih_petugas.addItem(teks, p["id_petugas"])
        self.input_target = QDateEdit(QDate.currentDate().addDays(7))
        self.input_target.setCalendarPopup(True)

        form = QFormLayout()
        form.addRow("Fasilitas", QLabel(baris["nama_fasilitas"]))
        form.addRow("Petugas", self.pilih_petugas)
        form.addRow("Target selesai", self.input_target)

        tombol_simpan = QPushButton("Tugaskan")
        tombol_batal = QPushButton("Batal")
        tombol_simpan.clicked.connect(self.simpan)
        tombol_batal.clicked.connect(self.reject)
        baris_tombol = QHBoxLayout()
        baris_tombol.addStretch()
        baris_tombol.addWidget(tombol_simpan)
        baris_tombol.addWidget(tombol_batal)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

    def simpan(self):
        try:
            penugasan.tugaskan(self.id_pengaduan, self.pilih_petugas.currentData(),
                               self.input_target.date().toString("yyyy-MM-dd"), self.user)
        except ValueError as e:
            QMessageBox.warning(self, "Tidak dapat menugaskan", str(e))
            return
        self.accept()


class PenugasanPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.daftar = []

        judul = QLabel("<h2>Penugasan Petugas (khusus Admin)</h2>Pengaduan berstatus Diajukan menunggu diverifikasi")

        self.tabel = QTableWidget(0, 7)
        self.tabel.setHorizontalHeaderLabels(["No Tiket", "Tanggal", "Pelapor", "Fasilitas",
                                              "Kategori", "Lokasi", "Urgensi"])
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabel.horizontalHeader().setStretchLastSection(True)

        tombol_tugas = QPushButton("Tugaskan")
        tombol_tolak = QPushButton("Tolak")
        tombol_tugas.clicked.connect(self.tugaskan)
        tombol_tolak.clicked.connect(self.tolak)
        baris_tombol = QHBoxLayout()
        baris_tombol.addStretch()
        baris_tombol.addWidget(tombol_tugas)
        baris_tombol.addWidget(tombol_tolak)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addWidget(self.tabel)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

    def muat_data(self):
        self.daftar = pengaduan.ambil_semua("", "Diajukan")
        self.tabel.setRowCount(len(self.daftar))
        for i, baris in enumerate(self.daftar):
            isi = [baris["no_tiket"], baris["tanggal_lapor"], baris["nama_pelapor"], baris["nama_fasilitas"],
                   baris["nama_kategori"], baris["lokasi"], baris["urgensi"]]
            for j, nilai in enumerate(isi):
                self.tabel.setItem(i, j, QTableWidgetItem(nilai))

    def baris_dipilih(self):
        nomor = self.tabel.currentRow()
        if nomor < 0:
            QMessageBox.information(self, "Informasi", "Pilih satu pengaduan pada tabel dulu.")
            return None
        return self.daftar[nomor]

    def tugaskan(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        form = FormTugas(self.user, baris)
        if form.exec():
            self.muat_data()

    def tolak(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        alasan, ok = QInputDialog.getText(self, "Tolak Pengaduan", "Alasan penolakan " + baris["no_tiket"] + ":")
        if not ok:
            return
        try:
            penugasan.tolak(baris["id_pengaduan"], alasan, self.user)
        except ValueError as e:
            QMessageBox.warning(self, "Tidak dapat menolak", str(e))
        self.muat_data()
