from PySide6.QtCore import QDate
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QDateEdit, QFileDialog, QHBoxLayout, QLabel,
                               QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from functions import laporan


class LaporanPage(QWidget):
    def __init__(self):
        super().__init__()
        self.kolom = []
        self.baris = []

        judul = QLabel("<h2>Laporan dan Rekapitulasi</h2>")

        self.pilih_jenis = QComboBox()
        self.pilih_jenis.addItems(list(laporan.JENIS_LAPORAN.keys()))
        self.tgl_awal = QDateEdit(QDate(QDate.currentDate().year(), 1, 1))
        self.tgl_akhir = QDateEdit(QDate.currentDate())
        for tanggal in (self.tgl_awal, self.tgl_akhir):
            tanggal.setCalendarPopup(True)
        tombol_tampil = QPushButton("Tampilkan")
        tombol_ekspor = QPushButton("Ekspor CSV")
        tombol_tampil.clicked.connect(self.tampilkan)
        tombol_ekspor.clicked.connect(self.ekspor)

        baris_atas = QHBoxLayout()
        baris_atas.addWidget(QLabel("Jenis"))
        baris_atas.addWidget(self.pilih_jenis)
        baris_atas.addWidget(QLabel("Dari"))
        baris_atas.addWidget(self.tgl_awal)
        baris_atas.addWidget(QLabel("Sampai"))
        baris_atas.addWidget(self.tgl_akhir)
        baris_atas.addWidget(tombol_tampil)
        baris_atas.addStretch()
        baris_atas.addWidget(tombol_ekspor)

        self.tabel = QTableWidget(0, 0)
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.horizontalHeader().setStretchLastSection(True)
        self.label_jumlah = QLabel("")

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(baris_atas)
        layout.addWidget(self.tabel)
        layout.addWidget(self.label_jumlah)
        self.setLayout(layout)

    def muat_data(self):
        self.tampilkan()

    def tampilkan(self):
        awal = self.tgl_awal.date().toString("yyyy-MM-dd")
        akhir = self.tgl_akhir.date().toString("yyyy-MM-dd")
        if akhir < awal:
            QMessageBox.warning(self, "Tanggal salah", "Tanggal akhir tidak boleh lebih awal dari tanggal awal.")
            return
        self.kolom, self.baris = laporan.ambil_laporan(self.pilih_jenis.currentText(), awal, akhir)
        self.tabel.setColumnCount(len(self.kolom))
        self.tabel.setHorizontalHeaderLabels(self.kolom)
        self.tabel.setRowCount(len(self.baris))
        for i, baris in enumerate(self.baris):
            for j, nilai in enumerate(baris):
                self.tabel.setItem(i, j, QTableWidgetItem(str(nilai)))
        self.label_jumlah.setText(str(len(self.baris)) + " baris")

    def ekspor(self):
        if len(self.baris) == 0:
            QMessageBox.information(self, "Informasi", "Tidak ada data untuk diekspor.")
            return
        nama, _ = QFileDialog.getSaveFileName(self, "Simpan CSV", "laporan.csv", "File CSV (*.csv)")
        if nama == "":
            return
        laporan.ekspor_csv(nama, self.kolom, self.baris)
        QMessageBox.information(self, "Berhasil", "Laporan disimpan di:\n" + nama)
