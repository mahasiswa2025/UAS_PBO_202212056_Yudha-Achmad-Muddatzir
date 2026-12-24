"""
Modul Model Entitas untuk Sistem Inventaris Lab/Kampus.
Menerapkan 4 Pilar OOP: Abstraction, Encapsulation, Inheritance, dan Polymorphism,
serta Special/Dunder Methods (__str__ dan __repr__).
"""

from abc import ABC, abstractmethod
from datetime import datetime
from exceptions import InputKosongError, NilaiNegatifError


class AsetBarang(ABC):
    """Abstract Base Class untuk seluruh aset barang di laboratorium/kampus."""

    def __init__(self, kode_aset: str, nama: str, harga_awal: float, tahun_beli: int, stok: int):
        self.kode_aset = kode_aset
        self.nama = nama
        self.harga_awal = harga_awal
        self.tahun_beli = tahun_beli
        self.stok = stok

    # --- Encapsulation: Getter dan Setter dengan @property ---
    @property
    def kode_aset(self) -> str:
        return self.__kode_aset

    @kode_aset.setter
    def kode_aset(self, value: str):
        if not value or not str(value).strip():
            raise InputKosongError("Kode Aset")
        self.__kode_aset = str(value).strip().upper()

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, value: str):
        if not value or not str(value).strip():
            raise InputKosongError("Nama Barang")
        self.__nama = str(value).strip()

    @property
    def harga_awal(self) -> float:
        return self.__harga_awal

    @harga_awal.setter
    def harga_awal(self, value: float):
        try:
            nilai = float(value)
        except (TypeError, ValueError):
            raise NilaiNegatifError("Harga Awal", value)
        if nilai <= 0:
            raise NilaiNegatifError("Harga Awal", nilai)
        self.__harga_awal = nilai

    @property
    def tahun_beli(self) -> int:
        return self.__tahun_beli

    @tahun_beli.setter
    def tahun_beli(self, value: int):
        try:
            tahun = int(value)
        except (TypeError, ValueError):
            raise NilaiNegatifError("Tahun Beli", value)
        tahun_sekarang = datetime.now().year
        if tahun < 1990 or tahun > tahun_sekarang:
            raise NilaiNegatifError("Tahun Beli", tahun)
        self.__tahun_beli = tahun

    @property
    def stok(self) -> int:
        return self.__stok

    @stok.setter
    def stok(self, value: int):
        try:
            jumlah = int(value)
        except (TypeError, ValueError):
            raise NilaiNegatifError("Stok", value)
        if jumlah < 0:
            raise NilaiNegatifError("Stok", jumlah)
        self.__stok = jumlah

    def usia_aset(self) -> int:
        """Menghitung usia aset dalam tahun."""
        return max(0, datetime.now().year - self.__tahun_beli)

    # --- Abstraction: Abstract Methods ---
    @abstractmethod
    def kategori(self) -> str:
        """Mengembalikan nama kategori aset."""
        pass

    @abstractmethod
    def hitung_nilai_sekarang(self) -> float:
        """Menghitung nilai aset saat ini setelah penyusutan."""
        pass

    @abstractmethod
    def aturan_peminjaman(self) -> str:
        """Mengembalikan aturan peminjaman khusus kategori aset."""
        pass

    # --- Special / Dunder Methods ---
    def __str__(self) -> str:
        return (
            f"[{self.kategori()}] {self.kode_aset} - {self.nama} "
            f"(Stok: {self.stok}, Nilai Sekarang: Rp{self.hitung_nilai_sekarang():,.0f})"
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(kode_aset={self.kode_aset!r}, "
            f"nama={self.nama!r}, harga_awal={self.harga_awal!r}, "
            f"tahun_beli={self.tahun_beli!r}, stok={self.stok!r})"
        )


class PerangkatElektronik(AsetBarang):
    """Subclass untuk aset Perangkat Elektronik (penyusutan 20% per tahun)."""

    TARIF_PENYUSUTAN = 0.20

    def __init__(self, kode_aset: str, nama: str, harga_awal: float, tahun_beli: int, stok: int):
        super().__init__(kode_aset, nama, harga_awal, tahun_beli, stok)

    def kategori(self) -> str:
        return "Elektronik"

    def hitung_nilai_sekarang(self) -> float:
        """Penyusutan 20% per tahun dari harga awal, minimal 10% dari harga awal."""
        usia = self.usia_aset()
        faktor = max(0.10, 1.0 - (self.TARIF_PENYUSUTAN * usia))
        return round(self.harga_awal * faktor, 2)

    def aturan_peminjaman(self) -> str:
        return "Maks. 3 hari, wajib izin Kepala Lab"


class Furnitur(AsetBarang):
    """Subclass untuk aset Furnitur (penyusutan 5% per tahun)."""

    TARIF_PENYUSUTAN = 0.05

    def __init__(self, kode_aset: str, nama: str, harga_awal: float, tahun_beli: int, stok: int):
        super().__init__(kode_aset, nama, harga_awal, tahun_beli, stok)

    def kategori(self) -> str:
        return "Furnitur"

    def hitung_nilai_sekarang(self) -> float:
        """Penyusutan 5% per tahun dari harga awal, minimal 20% dari harga awal."""
        usia = self.usia_aset()
        faktor = max(0.20, 1.0 - (self.TARIF_PENYUSUTAN * usia))
        return round(self.harga_awal * faktor, 2)

    def aturan_peminjaman(self) -> str:
        return "Maks. 14 hari, hanya di area kampus"
