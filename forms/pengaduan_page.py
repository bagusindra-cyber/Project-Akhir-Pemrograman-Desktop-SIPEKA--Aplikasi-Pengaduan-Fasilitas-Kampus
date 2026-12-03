from PySide6.QtCore import QDate
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDateEdit, QHBoxLayout, QInputDialog,
                               QLabel, QLineEdit, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from functions import auth, kategori, pengaduan, penugasan
from forms.form_detail import FormDetail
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
        self.pilih_status.addItems(["Semua status", "Diajukan", "Ditugaskan", "Diproses", "Selesai", "Ditolak"])
        self.pilih_kategori = QComboBox()
        self.cek_tanggal = QCheckBox("Rentang tanggal")
        self.tgl_awal = QDateEdit(QDate.currentDate().addMonths(-1))
        self.tgl_akhir = QDateEdit(QDate.currentDate())
        for tanggal in (self.tgl_awal, self.tgl_akhir):
            tanggal.setCalendarPopup(True)
        tombol_cari = QPushButton("Cari")
        tombol_reset = QPushButton("Reset")
        tombol_cari.clicked.connect(self.muat_data)
        tombol_reset.clicked.connect(self.reset_filter)
        self.input_cari.returnPressed.connect(self.muat_data)

        baris_cari = QHBoxLayout()
        baris_cari.addWidget(self.input_cari)
        baris_cari.addWidget(self.pilih_status)
        baris_cari.addWidget(self.pilih_kategori)
        baris_tanggal = QHBoxLayout()
        baris_tanggal.addWidget(self.cek_tanggal)
        baris_tanggal.addWidget(self.tgl_awal)
        baris_tanggal.addWidget(QLabel("sampai"))
        baris_tanggal.addWidget(self.tgl_akhir)
        baris_tanggal.addStretch()
        baris_tanggal.addWidget(tombol_cari)
        baris_tanggal.addWidget(tombol_reset)

        self.tabel = QTableWidget(0, 8)
        self.tabel.setHorizontalHeaderLabels(["No Tiket", "Tanggal", "Pelapor", "Fasilitas",
                                              "Kategori", "Lokasi", "Urgensi", "Status"])
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabel.horizontalHeader().setStretchLastSection(True)

        self.label_jumlah = QLabel("")
        tombol_detail = QPushButton("Detail")
        tombol_proses = QPushButton("Mulai Proses")
        tombol_selesai = QPushButton("Selesaikan")
        tombol_tambah = QPushButton("Tambah")
        tombol_ubah = QPushButton("Ubah")
        tombol_hapus = QPushButton("Hapus")
        tombol_detail.clicked.connect(self.detail)
        tombol_proses.clicked.connect(self.mulai_proses)
        tombol_selesai.clicked.connect(self.selesaikan)
        tombol_tambah.clicked.connect(self.tambah)
        tombol_ubah.clicked.connect(self.ubah)
        tombol_hapus.clicked.connect(self.hapus)

        baris_tombol = QHBoxLayout()
        baris_tombol.addWidget(self.label_jumlah)
        baris_tombol.addStretch()
        baris_tombol.addWidget(tombol_detail)
        baris_tombol.addWidget(tombol_proses)
        baris_tombol.addWidget(tombol_selesai)
        baris_tombol.addWidget(tombol_tambah)
        baris_tombol.addWidget(tombol_ubah)
        if auth.boleh(user["role"], "hapus_pengaduan"):
            baris_tombol.addWidget(tombol_hapus)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(baris_cari)
        layout.addLayout(baris_tanggal)
        layout.addWidget(self.tabel)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

    def isi_pilihan_kategori(self):
        terpilih = self.pilih_kategori.currentData()
        self.pilih_kategori.clear()
        self.pilih_kategori.addItem("Semua kategori", 0)
        for k in kategori.ambil_semua():
            self.pilih_kategori.addItem(k["nama_kategori"], k["id_kategori"])
        indeks = self.pilih_kategori.findData(terpilih)
        self.pilih_kategori.setCurrentIndex(max(0, indeks))

    def muat_data(self):
        self.isi_pilihan_kategori()
        status = self.pilih_status.currentText()
        if status == "Semua status":
            status = ""
        tgl_awal = ""
        tgl_akhir = ""
        if self.cek_tanggal.isChecked():
            tgl_awal = self.tgl_awal.date().toString("yyyy-MM-dd")
            tgl_akhir = self.tgl_akhir.date().toString("yyyy-MM-dd")
        self.daftar = pengaduan.ambil_semua(self.input_cari.text(), status,
                                            self.pilih_kategori.currentData(), tgl_awal, tgl_akhir)
        self.tabel.setRowCount(len(self.daftar))
        for i, baris in enumerate(self.daftar):
            isi = [baris["no_tiket"], baris["tanggal_lapor"], baris["nama_pelapor"], baris["nama_fasilitas"],
                   baris["nama_kategori"], baris["lokasi"], baris["urgensi"], baris["status"]]
            for j, nilai in enumerate(isi):
                self.tabel.setItem(i, j, QTableWidgetItem(nilai))
        self.label_jumlah.setText(str(len(self.daftar)) + " pengaduan ditampilkan")

    def reset_filter(self):
        self.input_cari.clear()
        self.pilih_status.setCurrentIndex(0)
        self.pilih_kategori.setCurrentIndex(0)
        self.cek_tanggal.setChecked(False)
        self.muat_data()

    def baris_dipilih(self):
        nomor = self.tabel.currentRow()
        if nomor < 0:
            QMessageBox.information(self, "Informasi", "Pilih satu pengaduan pada tabel dulu.")
            return None
        return self.daftar[nomor]

    def jalankan_aksi(self, fungsi, *argumen):
        try:
            fungsi(*argumen)
        except ValueError as e:
            QMessageBox.warning(self, "Tidak dapat diproses", str(e))
        self.muat_data()

    def detail(self):
        baris = self.baris_dipilih()
        if baris is not None:
            FormDetail(baris["id_pengaduan"]).exec()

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
            self.jalankan_aksi(pengaduan.hapus, baris["id_pengaduan"], self.user)

    def mulai_proses(self):
        baris = self.baris_dipilih()
        if baris is not None:
            self.jalankan_aksi(penugasan.mulai_proses, baris["id_pengaduan"], self.user)

    def selesaikan(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        hasil, ok = QInputDialog.getMultiLineText(self, "Selesaikan Pengaduan", "Hasil penanganan:")
        if ok:
            self.jalankan_aksi(penugasan.selesaikan, baris["id_pengaduan"], hasil, self.user)
