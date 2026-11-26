from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QInputDialog, QLabel, QLineEdit,
                               QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from functions import kategori


class KategoriPage(QWidget):
    def __init__(self):
        super().__init__()
        self.daftar = []

        judul = QLabel("<h2>Kategori Pengaduan (khusus Admin)</h2>")

        self.tabel = QTableWidget(0, 2)
        self.tabel.setHorizontalHeaderLabels(["ID", "Nama Kategori"])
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
        baris_tombol.addWidget(tombol_hapus)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addWidget(self.tabel)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

    def muat_data(self):
        self.daftar = kategori.ambil_semua()
        self.tabel.setRowCount(len(self.daftar))
        for i, baris in enumerate(self.daftar):
            self.tabel.setItem(i, 0, QTableWidgetItem(str(baris["id_kategori"])))
            self.tabel.setItem(i, 1, QTableWidgetItem(baris["nama_kategori"]))

    def baris_dipilih(self):
        nomor = self.tabel.currentRow()
        if nomor < 0:
            QMessageBox.information(self, "Informasi", "Pilih satu kategori pada tabel dulu.")
            return None
        return self.daftar[nomor]

    def tambah(self):
        nama, ok = QInputDialog.getText(self, "Tambah Kategori", "Nama kategori:")
        if not ok:
            return
        try:
            kategori.tambah(nama)
        except ValueError as e:
            QMessageBox.warning(self, "Peringatan", str(e))
        self.muat_data()

    def ubah(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        nama, ok = QInputDialog.getText(self, "Ubah Kategori", "Nama kategori:",
                                        QLineEdit.EchoMode.Normal, baris["nama_kategori"])
        if not ok:
            return
        try:
            kategori.ubah(baris["id_kategori"], nama)
        except ValueError as e:
            QMessageBox.warning(self, "Peringatan", str(e))
        self.muat_data()

    def hapus(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        jawaban = QMessageBox.question(self, "Konfirmasi", "Hapus kategori " + baris["nama_kategori"] + "?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if jawaban != QMessageBox.StandardButton.Yes:
            return
        try:
            kategori.hapus(baris["id_kategori"])
        except ValueError as e:
            QMessageBox.warning(self, "Peringatan", str(e))
        self.muat_data()
