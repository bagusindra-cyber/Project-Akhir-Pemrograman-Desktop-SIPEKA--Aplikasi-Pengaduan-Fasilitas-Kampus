from PySide6.QtWidgets import QDialog, QFormLayout, QHBoxLayout, QLineEdit, QPushButton, QVBoxLayout


class FormIsian(QDialog):
    def __init__(self, judul, daftar_label, nilai_awal=None, kolom_sandi=-1):
        super().__init__()
        self.setWindowTitle(judul)
        self.setMinimumWidth(360)
        self.daftar_input = []

        form = QFormLayout()
        for nomor, label in enumerate(daftar_label):
            isian = QLineEdit()
            if nilai_awal is not None and nilai_awal[nomor] is not None:
                isian.setText(str(nilai_awal[nomor]))
            if nomor == kolom_sandi:
                isian.setEchoMode(QLineEdit.EchoMode.Password)
            self.daftar_input.append(isian)
            form.addRow(label, isian)

        tombol_simpan = QPushButton("Simpan")
        tombol_batal = QPushButton("Batal")
        tombol_simpan.clicked.connect(self.accept)
        tombol_batal.clicked.connect(self.reject)
        baris_tombol = QHBoxLayout()
        baris_tombol.addStretch()
        baris_tombol.addWidget(tombol_simpan)
        baris_tombol.addWidget(tombol_batal)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

    def hasil(self):
        return [isian.text() for isian in self.daftar_input]
