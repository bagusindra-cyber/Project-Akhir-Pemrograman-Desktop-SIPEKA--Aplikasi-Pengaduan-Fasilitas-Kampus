import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication

from functions import data_awal
from forms.login_window import LoginWindow
from forms.main_window import MainWindow

data_awal.siapkan_database()

app = QApplication(sys.argv)
login = LoginWindow()
utama = None


def buka_utama(user):
    global utama
    utama = MainWindow(user)
    utama.logout.connect(kembali_ke_login)
    utama.show()
    login.hide()


def kembali_ke_login():
    global utama
    login.kosongkan()
    login.show()
    utama.close()
    utama = None


login.berhasil.connect(buka_utama)
login.show()
sys.exit(app.exec())
