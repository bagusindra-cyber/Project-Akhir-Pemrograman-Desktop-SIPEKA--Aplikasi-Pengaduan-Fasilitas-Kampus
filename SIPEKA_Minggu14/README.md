# SIPEKA - Tugas Project Mandiri Pemrograman Desktop, Minggu ke-14

## Menjalankan di komputer lain
1. Pasang Python 3.10 atau lebih baru.
2. `pip install -r requirements.txt`
3. `cd source_code` lalu `python main.py`
   Database `database/sipeka.db` ikut terbawa. Bila dihapus, dibuat ulang otomatis lengkap dengan data contoh.

## Akun
| Username  | Password    | Role                         |
|-----------|-------------|------------------------------|
| admin     | admin123    | Admin                        |
| operator  | operator123 | Operator                     |
| operator2 | operator123 | Operator (nonaktif, uji login ditolak) |

## Pengujian tanpa GUI
`cd source_code` lalu `python tests/test_fungsi.py` (15 skenario)

## Membuat berkas .exe (opsional, di Windows)
`pip install pyinstaller` lalu di folder source_code: `pyinstaller --onefile --windowed main.py`
