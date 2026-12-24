"""
Modul Database Manager untuk Sistem Inventaris Lab/Kampus.
Mengelola koneksi SQLite, operasi CRUD, dan Collections of Objects (list & dict).
"""

import sqlite3
from typing import Dict, List
from models import AsetBarang, PerangkatElektronik, Furnitur
from exceptions import DataTidakDitemukanError, InventarisError


class DatabaseManager:
    """Mengelola persistensi data aset barang menggunakan SQLite."""

    def __init__(self, db_name: str = "inventaris_lab.db"):
        self.db_name = db_name
        self.koleksi_aset: List[AsetBarang] = []
        self.indeks_aset: Dict[str, AsetBarang] = {}
        self._buat_tabel()

    def _get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_name)

    def _buat_tabel(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS aset_barang (
                    kode_aset TEXT PRIMARY KEY,
                    nama TEXT NOT NULL,
                    kategori TEXT NOT NULL,
                    harga_awal REAL NOT NULL,
                    tahun_beli INTEGER NOT NULL,
                    stok INTEGER NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def _buat_objek_aset(
        kode_aset: str, nama: str, kategori: str, harga_awal: float, tahun_beli: int, stok: int
    ) -> AsetBarang:
        """Factory method untuk membentuk objek turunan AsetBarang sesuai kategori."""
        if kategori == "Elektronik":
            return PerangkatElektronik(kode_aset, nama, harga_awal, tahun_beli, stok)
        elif kategori == "Furnitur":
            return Furnitur(kode_aset, nama, harga_awal, tahun_beli, stok)
        raise InventarisError(f"Kategori '{kategori}' tidak dikenali!")

    def tambah_aset(self, aset: AsetBarang):
        """Menambahkan objek AsetBarang baru ke database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    """
                    INSERT INTO aset_barang (kode_aset, nama, kategori, harga_awal, tahun_beli, stok)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        aset.kode_aset,
                        aset.nama,
                        aset.kategori(),
                        aset.harga_awal,
                        aset.tahun_beli,
                        aset.stok,
                    ),
                )
                conn.commit()
            except sqlite3.IntegrityError:
                raise InventarisError(f"Kode aset '{aset.kode_aset}' sudah terdaftar!")

    def muat_semua_aset(self) -> List[AsetBarang]:
        """Memuat seluruh data dari SQLite ke dalam list dan dictionary of objects."""
        self.koleksi_aset.clear()
        self.indeks_aset.clear()

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT kode_aset, nama, kategori, harga_awal, tahun_beli, stok FROM aset_barang ORDER BY kode_aset ASC"
            )
            rows = cursor.fetchall()

        for row in rows:
            kode_aset, nama, kategori, harga_awal, tahun_beli, stok = row
            objek = self._buat_objek_aset(kode_aset, nama, kategori, harga_awal, tahun_beli, stok)
            self.koleksi_aset.append(objek)
            self.indeks_aset[objek.kode_aset] = objek

        return self.koleksi_aset

    def ubah_aset(self, aset: AsetBarang):
        """Memperbarui data aset di database berdasarkan kode_aset."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE aset_barang
                SET nama = ?, kategori = ?, harga_awal = ?, tahun_beli = ?, stok = ?
                WHERE kode_aset = ?
                """,
                (
                    aset.nama,
                    aset.kategori(),
                    aset.harga_awal,
                    aset.tahun_beli,
                    aset.stok,
                    aset.kode_aset,
                ),
            )
            if cursor.rowcount == 0:
                raise DataTidakDitemukanError(aset.kode_aset)
            conn.commit()

    def hapus_aset(self, kode_aset: str):
        """Menghapus data aset dari database berdasarkan kode_aset."""
        kode = kode_aset.strip().upper()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM aset_barang WHERE kode_aset = ?", (kode,))
            if cursor.rowcount == 0:
                raise DataTidakDitemukanError(kode)
            conn.commit()
