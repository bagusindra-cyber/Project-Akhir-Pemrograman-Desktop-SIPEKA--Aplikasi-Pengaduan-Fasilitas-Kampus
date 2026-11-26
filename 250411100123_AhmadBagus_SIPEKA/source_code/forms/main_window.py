from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QListWidget, QMainWindow, QMessageBox,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from functions import auth
from forms.dashboard_page import DashboardPage
from forms.kategori_page import KategoriPage
from forms.pengaduan_page import PengaduanPage


class MainWindow(QMainWindow):
    logout = Signal()

    def __init__(self, user):
        super().__init__()
        self.setWindowTitle("SIPEKA - Sistem Pengaduan Fasilitas Kampus")
        self.resize(1100, 650)

        self.daftar_halaman = [
            ("Dashboard", DashboardPage(user)),
            ("Data Pengaduan", PengaduanPage(user)),
        ]
        if auth.boleh(user["role"], "kelola_kategori"):
            self.daftar_halaman.append(("Kategori", KategoriPage()))

        self.menu = QListWidget()
        self.menu.setFixedWidth(180)
        self.halaman = QStackedWidget()
        for nama, widget in self.daftar_halaman:
            self.menu.addItem(nama)
            self.halaman.addWidget(widget)
        self.menu.currentRowChanged.connect(self.ganti_halaman)

        info = QLabel(user["nama"] + "\nRole: " + user["role"])
        tombol_logout = QPushButton("Logout")
        tombol_logout.clicked.connect(self.keluar)

        kiri = QVBoxLayout()
        kiri.addWidget(QLabel("<h2>SIPEKA</h2>"))
        kiri.addWidget(self.menu)
        kiri.addWidget(info)
        kiri.addWidget(tombol_logout)

        layout = QHBoxLayout()
        layout.addLayout(kiri)
        layout.addWidget(self.halaman)

        isi = QWidget()
        isi.setLayout(layout)
        self.setCentralWidget(isi)

        self.statusBar().showMessage("Login sebagai " + user["nama"])
        self.menu.setCurrentRow(0)

    def ganti_halaman(self, nomor):
        self.halaman.setCurrentIndex(nomor)
        self.daftar_halaman[nomor][1].muat_data()

    def keluar(self):
        jawaban = QMessageBox.question(self, "Logout", "Keluar dari akun ini?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if jawaban == QMessageBox.StandardButton.Yes:
            self.logout.emit()
