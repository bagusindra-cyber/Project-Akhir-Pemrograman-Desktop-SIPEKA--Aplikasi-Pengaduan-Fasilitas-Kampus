from PySide6.QtCore import QDate
from PySide6.QtWidgets import (QComboBox, QDateEdit, QDialog, QFormLayout, QHBoxLayout,
                               QLineEdit, QMessageBox, QPushButton, QTextEdit, QVBoxLayout)

from functions import kategori, pengaduan


class FormPengaduan(QDialog):
    def __init__(self, user, id_pengaduan=None):
        super().__init__()
        self.user = user
        self.id_pengaduan = id_pengaduan
        if id_pengaduan is None:
            self.setWindowTitle("Tambah Pengaduan")
        else:
            self.setWindowTitle("Ubah Pengaduan")
        self.setMinimumWidth(420)

        self.input_tanggal = QDateEdit(QDate.currentDate())
        self.input_tanggal.setCalendarPopup(True)
        self.input_pelapor = QLineEdit()
        self.input_fasilitas = QLineEdit()
        self.pilih_kategori = QComboBox()
        for k in kategori.ambil_semua():
            self.pilih_kategori.addItem(k["nama_kategori"], k["id_kategori"])
        self.pilih_lokasi = QComboBox()
        for l in pengaduan.ambil_lokasi():
            self.pilih_lokasi.addItem(l["nama_gedung"] + " " + l["nama_ruang"], l["id_lokasi"])
        self.pilih_urgensi = QComboBox()
        self.pilih_urgensi.addItems(["Rendah", "Sedang", "Tinggi"])
        self.pilih_status = QComboBox()
        self.pilih_status.addItems(["Diajukan", "Diproses", "Selesai", "Ditolak"])
        self.input_deskripsi = QTextEdit()

        form = QFormLayout()
        form.addRow("Tanggal lapor", self.input_tanggal)
        form.addRow("Nama pelapor", self.input_pelapor)
        form.addRow("Nama fasilitas", self.input_fasilitas)
        form.addRow("Kategori", self.pilih_kategori)
        form.addRow("Lokasi", self.pilih_lokasi)
        form.addRow("Urgensi", self.pilih_urgensi)
        form.addRow("Status", self.pilih_status)
        form.addRow("Deskripsi", self.input_deskripsi)

        tombol_simpan = QPushButton("Simpan")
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

        if id_pengaduan is not None:
            self.isi_form()

    def isi_form(self):
        data = pengaduan.ambil_satu(self.id_pengaduan)
        self.input_tanggal.setDate(QDate.fromString(data["tanggal_lapor"], "yyyy-MM-dd"))
        self.input_pelapor.setText(data["nama_pelapor"])
        self.input_fasilitas.setText(data["nama_fasilitas"])
        self.pilih_kategori.setCurrentIndex(self.pilih_kategori.findData(data["id_kategori"]))
        self.pilih_lokasi.setCurrentIndex(self.pilih_lokasi.findData(data["id_lokasi"]))
        self.pilih_urgensi.setCurrentText(data["urgensi"])
        self.pilih_status.setCurrentText(data["status"])
        self.input_deskripsi.setPlainText(data["deskripsi"])

    def simpan(self):
        data = {
            "tanggal": self.input_tanggal.date().toString("yyyy-MM-dd"),
            "nama_pelapor": self.input_pelapor.text(),
            "nama_fasilitas": self.input_fasilitas.text(),
            "id_kategori": self.pilih_kategori.currentData(),
            "id_lokasi": self.pilih_lokasi.currentData(),
            "urgensi": self.pilih_urgensi.currentText(),
            "status": self.pilih_status.currentText(),
            "deskripsi": self.input_deskripsi.toPlainText(),
        }
        try:
            if self.id_pengaduan is None:
                pengaduan.tambah(data, self.user["id_user"])
            else:
                pengaduan.ubah(self.id_pengaduan, data)
        except ValueError as e:
            QMessageBox.warning(self, "Data belum lengkap", str(e))
            return
        self.accept()
