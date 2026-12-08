from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QCheckBox, QFormLayout, QLabel, QLineEdit,
                               QPushButton, QVBoxLayout, QWidget)

from functions import auth


class LoginWindow(QWidget):
    berhasil = Signal(dict)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("SIPEKA - Login")
        self.setFixedWidth(360)

        judul = QLabel("<h2>SIPEKA</h2>Sistem Pengaduan Fasilitas Kampus")

        self.input_username = QLineEdit()
        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.cek_tampil = QCheckBox("Tampilkan password")
        self.cek_tampil.toggled.connect(self.tampilkan_password)

        form = QFormLayout()
        form.addRow("Username", self.input_username)
        form.addRow("Password", self.input_password)
        form.addRow("", self.cek_tampil)

        self.label_error = QLabel("")
        self.label_error.setStyleSheet("color: red")

        tombol_masuk = QPushButton("Masuk")
        tombol_masuk.clicked.connect(self.proses_login)
        self.input_password.returnPressed.connect(self.proses_login)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(form)
        layout.addWidget(self.label_error)
        layout.addWidget(tombol_masuk)
        self.setLayout(layout)

    def tampilkan_password(self, tampil):
        if tampil:
            self.input_password.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.input_password.setEchoMode(QLineEdit.EchoMode.Password)

    def proses_login(self):
        try:
            user = auth.login(self.input_username.text().strip(), self.input_password.text())
        except ValueError as e:
            self.label_error.setText(str(e))
            self.input_password.clear()
            return
        self.label_error.setText("")
        self.berhasil.emit(user)

    def kosongkan(self):
        self.input_username.clear()
        self.input_password.clear()
        self.label_error.setText("")
        self.cek_tampil.setChecked(False)
