"""
Modul Custom Exception untuk Sistem Inventaris Lab/Kampus.
Digunakan untuk validasi aturan bisnis dan input pengguna.
"""


class InventarisError(Exception):
    """Base exception untuk seluruh error pada sistem inventaris."""
    pass


class InputKosongError(InventarisError):
    """Dilemparkan ketika field wajib diisi namun kosong."""
    def __init__(self, nama_field: str):
        super().__init__(f"Input '{nama_field}' tidak boleh kosong!")
        self.nama_field = nama_field


class NilaiNegatifError(InventarisError):
    """Dilemparkan ketika nilai numerik (harga, stok, tahun) bernilai negatif atau tidak valid."""
    def __init__(self, nama_field: str, nilai):
        super().__init__(f"Nilai '{nama_field}' ({nilai}) tidak boleh negatif atau tidak valid!")
        self.nama_field = nama_field
        self.nilai = nilai


class StokTidakCukupError(InventarisError):
    """Dilemparkan ketika stok tidak mencukupi atau melebihi batas yang diizinkan."""
    def __init__(self, pesan: str = "Stok barang tidak mencukupi!"):
        super().__init__(pesan)


class DataTidakDitemukanError(InventarisError):
    """Dilemparkan ketika data aset dengan kode tertentu tidak ditemukan di database."""
    def __init__(self, kode_aset: str):
        super().__init__(f"Data aset dengan kode '{kode_aset}' tidak ditemukan!")
        self.kode_aset = kode_aset
