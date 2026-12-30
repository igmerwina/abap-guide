# Teks simulator jurnal dan parser CSV di build.py
PASANGAN = [
    ('Simulator jurnal', 'Journal simulator'),
    ('Akun contoh, company code 1000, mata uang IDR. Ini tiruan di browser, tidak terhubung ke SAP.', 'Sample accounts, company code 1000, currency IDR. A mock in the browser, not connected to SAP.'),
    ('Pencairan pinjaman', 'Loan disbursement'), ('Latihan angsuran', 'Instalment exercise'), ('Beban sewa', 'Rent expense'),
    ('<span>Akun</span>', '<span>Account</span>'), ('<span>Kredit</span>', '<span>Credit</span>'),
    ('Tambah baris', 'Add line'), ('>Periode <', '>Period <'), ('>Terbuka<', '>Open<'), ('>Tertutup<', '>Closed<'),
    ('Isi tabel BAPI yang dihasilkan', 'Resulting BAPI table contents'),
    ('Simulator parser CSV', 'CSV parser simulator'),
    ('Memakai aturan akun yang sama dengan simulator jurnal. Tidak terhubung ke SAP.', 'Uses the same account rules as the journal simulator. Not connected to SAP.'),
    ('Isi file CSV', 'CSV file content'), ('ext_id;tgl;akun;cost_center;nilai;teks', 'ext_id;date;account;cost_center;amount;text'),
    (';Piutang\n', ';Receivable\n'), (';Beban sewa\n', ';Rent expense\n'), ('Salah format', 'Wrong format'),
    (';Piutang</textarea>', ';Receivable</textarea>'),
]


def ganti(s):
    for a, b in PASANGAN:
        s = s.replace(a, b)
    return s
