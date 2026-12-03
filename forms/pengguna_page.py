from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMessageBox,
                               QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from functions import pengguna
from forms.form_isian import FormIsian

DAFTAR_ROLE = ["admin", "operator"]


class PenggunaPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.daftar = []

        judul = QLabel("<h2>Kelola Pengguna (khusus Admin)</h2>Password disimpan dalam bentuk hash.")

        self.tabel = QTableWidget(0, 4)
        self.tabel.setHorizontalHeaderLabels(["Username", "Nama Lengkap", "Role", "Status"])
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabel.horizontalHeader().setStretchLastSection(True)

        tombol_tambah = QPushButton("Tambah")
        tombol_ubah = QPushButton("Ubah")
        tombol_reset = QPushButton("Reset Password")
        tombol_aktif = QPushButton("Aktif / Nonaktif")
        tombol_hapus = QPushButton("Hapus")
        tombol_tambah.clicked.connect(self.tambah)
        tombol_ubah.clicked.connect(self.ubah)
        tombol_reset.clicked.connect(self.reset_password)
        tombol_aktif.clicked.connect(self.ganti_aktif)
        tombol_hapus.clicked.connect(self.hapus)

        baris_tombol = QHBoxLayout()
        baris_tombol.addStretch()
        for tombol in (tombol_tambah, tombol_ubah, tombol_reset, tombol_aktif, tombol_hapus):
            baris_tombol.addWidget(tombol)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addWidget(self.tabel)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

    def muat_data(self):
        self.daftar = pengguna.ambil_semua()
        self.tabel.setRowCount(len(self.daftar))
        for i, baris in enumerate(self.daftar):
            status = "Aktif" if baris["aktif"] == 1 else "Nonaktif"
            isi = [baris["username"], baris["nama_lengkap"], baris["role"], status]
            for j, nilai in enumerate(isi):
                self.tabel.setItem(i, j, QTableWidgetItem(nilai))

    def baris_dipilih(self):
        nomor = self.tabel.currentRow()
        if nomor < 0:
            QMessageBox.information(self, "Informasi", "Pilih satu pengguna pada tabel dulu.")
            return None
        return self.daftar[nomor]

    def jalankan_aksi(self, fungsi, *argumen):
        try:
            fungsi(*argumen)
        except ValueError as e:
            QMessageBox.warning(self, "Tidak dapat diproses", str(e))
        self.muat_data()

    def pilih_role(self, role_awal):
        role, ok = QInputDialog.getItem(self, "Role", "Pilih role:", DAFTAR_ROLE, DAFTAR_ROLE.index(role_awal), False)
        return role, ok

    def tambah(self):
        form = FormIsian("Tambah Pengguna", ["Username", "Nama lengkap", "Password"], kolom_sandi=2)
        if not form.exec():
            return
        role, ok = self.pilih_role("operator")
        if ok:
            username, nama, password = form.hasil()
            self.jalankan_aksi(pengguna.tambah, username, nama, password, role)

    def ubah(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        form = FormIsian("Ubah Pengguna", ["Nama lengkap"], [baris["nama_lengkap"]])
        if not form.exec():
            return
        role, ok = self.pilih_role(baris["role"])
        if ok:
            self.jalankan_aksi(pengguna.ubah, baris["id_user"], form.hasil()[0], role, self.user)

    def reset_password(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        password, ok = QInputDialog.getText(self, "Reset Password", "Password baru untuk " + baris["username"] + ":",
                                            QLineEdit.EchoMode.Password)
        if ok:
            self.jalankan_aksi(pengguna.reset_password, baris["id_user"], password)

    def ganti_aktif(self):
        baris = self.baris_dipilih()
        if baris is not None:
            self.jalankan_aksi(pengguna.ubah_aktif, baris["id_user"], 1 - baris["aktif"], self.user)

    def hapus(self):
        baris = self.baris_dipilih()
        if baris is None:
            return
        jawaban = QMessageBox.question(self, "Konfirmasi", "Hapus pengguna " + baris["username"] + "?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if jawaban == QMessageBox.StandardButton.Yes:
            self.jalankan_aksi(pengguna.hapus, baris["id_user"], self.user)
