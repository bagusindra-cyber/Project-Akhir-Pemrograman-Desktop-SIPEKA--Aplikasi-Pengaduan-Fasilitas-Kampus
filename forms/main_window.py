from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QListWidget, QMainWindow, QMessageBox,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from functions import auth
from forms.dashboard_page import DashboardPage
from forms.laporan_page import LaporanPage
from forms.master_page import MasterPage
from forms.pengaduan_page import PengaduanPage
from forms.penugasan_page import PenugasanPage
from forms.pengguna_page import PenggunaPage


class MainWindow(QMainWindow):
    logout = Signal()

    def __init__(self, user):
        super().__init__()
        self.setWindowTitle("SIPEKA - Sistem Pengaduan Fasilitas Kampus")
        self.resize(1150, 680)

        self.daftar_halaman = [
            ("Dashboard", DashboardPage(user)),
            ("Data Pengaduan", PengaduanPage(user)),
        ]
        if auth.boleh(user["role"], "tugaskan"):
            self.daftar_halaman.append(("Penugasan *", PenugasanPage(user)))
        self.daftar_halaman.append(("Laporan", LaporanPage()))
        if auth.boleh(user["role"], "kelola_master"):
            self.daftar_halaman.append(("Master Data *", MasterPage()))
        if auth.boleh(user["role"], "kelola_pengguna"):
            self.daftar_halaman.append(("Kelola Pengguna *", PenggunaPage(user)))

        self.menu = QListWidget()
        self.menu.setFixedWidth(190)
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

        self.statusBar().showMessage("Login sebagai " + user["nama"] + "  |  * = menu khusus Admin")
        self.menu.setCurrentRow(0)

    def ganti_halaman(self, nomor):
        self.halaman.setCurrentIndex(nomor)
        self.daftar_halaman[nomor][1].muat_data()

    def keluar(self):
        jawaban = QMessageBox.question(self, "Logout", "Keluar dari akun ini?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if jawaban == QMessageBox.StandardButton.Yes:
            self.logout.emit()
