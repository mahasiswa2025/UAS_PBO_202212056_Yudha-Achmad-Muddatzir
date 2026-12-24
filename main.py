"""
Modul Utama (GUI Tkinter) untuk Sistem Inventaris Lab/Kampus.
Mengintegrasikan class AplikasiInventaris(tk.Tk), DatabaseManager,
Model OOP, serta penanganan Custom Exception dengan blok try-except-else-finally.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseManager
from models import PerangkatElektronik, Furnitur
from exceptions import InventarisError


class AplikasiInventaris(tk.Tk):
    """Antarmuka GUI berbasis objek untuk pengelolaan inventaris lab/kampus."""

    def __init__(self):
        super().__init__()
        self.title("Sistem Inventaris Lab & Kampus - UAS PBO")
        self.geometry("980x600")
        self.resizable(True, True)

        self.db = DatabaseManager("inventaris_lab.db")
        self._buat_widget()
        self._muat_data_tabel()

    def _buat_widget(self):
        # --- Header ---
        frame_header = tk.Frame(self, bg="#1e3a5f", pady=12)
        frame_header.pack(fill=tk.X)
        tk.Label(
            frame_header,
            text="SISTEM INVENTARIS LAB & KAMPUS",
            font=("Segoe UI", 15, "bold"),
            fg="white",
            bg="#1e3a5f",
        ).pack()

        # --- Form Input ---
        frame_form = tk.LabelFrame(self, text="Form Data Aset Barang", padx=12, pady=10)
        frame_form.pack(fill=tk.X, padx=15, pady=10)

        # Baris 0
        tk.Label(frame_form, text="Kode Aset:").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.entry_kode = tk.Entry(frame_form, width=22)
        self.entry_kode.grid(row=0, column=1, padx=8, pady=4, sticky=tk.W)

        tk.Label(frame_form, text="Nama Barang:").grid(row=0, column=2, sticky=tk.W, pady=4)
        self.entry_nama = tk.Entry(frame_form, width=30)
        self.entry_nama.grid(row=0, column=3, padx=8, pady=4, sticky=tk.W)

        tk.Label(frame_form, text="Kategori:").grid(row=0, column=4, sticky=tk.W, pady=4)
        self.combo_kategori = ttk.Combobox(
            frame_form, values=["Elektronik", "Furnitur"], state="readonly", width=18
        )
        self.combo_kategori.current(0)
        self.combo_kategori.grid(row=0, column=5, padx=8, pady=4, sticky=tk.W)

        # Baris 1
        tk.Label(frame_form, text="Harga Awal (Rp):").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.entry_harga = tk.Entry(frame_form, width=22)
        self.entry_harga.grid(row=1, column=1, padx=8, pady=4, sticky=tk.W)

        tk.Label(frame_form, text="Tahun Beli:").grid(row=1, column=2, sticky=tk.W, pady=4)
        self.entry_tahun = tk.Entry(frame_form, width=30)
        self.entry_tahun.grid(row=1, column=3, padx=8, pady=4, sticky=tk.W)

        tk.Label(frame_form, text="Stok:").grid(row=1, column=4, sticky=tk.W, pady=4)
        self.entry_stok = tk.Entry(frame_form, width=21)
        self.entry_stok.grid(row=1, column=5, padx=8, pady=4, sticky=tk.W)

        # --- Tombol Aksi ---
        frame_tombol = tk.Frame(self, pady=5)
        frame_tombol.pack(fill=tk.X, padx=15)

        tk.Button(
            frame_tombol, text="Tambah", width=14, bg="#2e7d32", fg="white", command=self._tambah_data
        ).pack(side=tk.LEFT, padx=5)
        tk.Button(
            frame_tombol, text="Ubah", width=14, bg="#1565c0", fg="white", command=self._ubah_data
        ).pack(side=tk.LEFT, padx=5)
        tk.Button(
            frame_tombol, text="Hapus", width=14, bg="#c62828", fg="white", command=self._hapus_data
        ).pack(side=tk.LEFT, padx=5)
        tk.Button(
            frame_tombol, text="Bersihkan Form", width=14, command=self._bersihkan_form
        ).pack(side=tk.LEFT, padx=5)

        # --- Tabel Treeview ---
        frame_tabel = tk.Frame(self)
        frame_tabel.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        kolom = ("kode", "nama", "kategori", "harga_awal", "tahun", "stok", "nilai_sekarang", "aturan")
        self.tree = ttk.Treeview(frame_tabel, columns=kolom, show="headings", height=12)

        heading_map = {
            "kode": ("Kode Aset", 90),
            "nama": ("Nama Barang", 160),
            "kategori": ("Kategori", 90),
            "harga_awal": ("Harga Awal", 110),
            "tahun": ("Tahun", 65),
            "stok": ("Stok", 55),
            "nilai_sekarang": ("Nilai Sekarang", 120),
            "aturan": ("Aturan Peminjaman", 220),
        }
        for col, (judul, lebar) in heading_map.items():
            self.tree.heading(col, text=judul)
            self.tree.column(col, width=lebar, anchor=tk.CENTER if col in ("kode", "tahun", "stok") else tk.W)

        scrollbar = ttk.Scrollbar(frame_tabel, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<<TreeviewSelect>>", self._pilih_baris)

        # --- Status Bar ---
        self.label_status = tk.Label(self, text="Siap.", bd=1, relief=tk.SUNKEN, anchor=tk.W, padx=10)
        self.label_status.pack(fill=tk.X, side=tk.BOTTOM)

    def _buat_objek_dari_form(self):
        kode = self.entry_kode.get()
        nama = self.entry_nama.get()
        kategori = self.combo_kategori.get()
        harga = self.entry_harga.get()
        tahun = self.entry_tahun.get()
        stok = self.entry_stok.get()

        if kategori == "Elektronik":
            return PerangkatElektronik(kode, nama, harga, tahun, stok)
        return Furnitur(kode, nama, harga, tahun, stok)

    def _tambah_data(self):
        try:
            aset = self._buat_objek_dari_form()
            self.db.tambah_aset(aset)
        except InventarisError as e:
            messagebox.showwarning("Validasi Gagal", str(e))
            self.label_status.config(text=f"Error: {e}")
        except Exception as e:
            messagebox.showerror("Error Sistem", f"Terjadi kesalahan: {e}")
        else:
            messagebox.showinfo("Sukses", f"Data berhasil ditambahkan:\n{aset}")
            self._bersihkan_form()
            self._muat_data_tabel()
        finally:
            self.update_idletasks()

    def _ubah_data(self):
        try:
            aset = self._buat_objek_dari_form()
            self.db.ubah_aset(aset)
        except InventarisError as e:
            messagebox.showwarning("Validasi Gagal", str(e))
            self.label_status.config(text=f"Error: {e}")
        except Exception as e:
            messagebox.showerror("Error Sistem", f"Terjadi kesalahan: {e}")
        else:
            messagebox.showinfo("Sukses", f"Data '{aset.kode_aset}' berhasil diperbarui.")
            self._bersihkan_form()
            self._muat_data_tabel()
        finally:
            self.update_idletasks()

    def _hapus_data(self):
        kode = self.entry_kode.get().strip()
        if not kode:
            messagebox.showwarning("Peringatan", "Pilih data pada tabel atau masukkan Kode Aset yang akan dihapus.")
            return

        if not messagebox.askyesno("Konfirmasi", f"Yakin ingin menghapus aset '{kode.upper()}'?"):
            return

        try:
            self.db.hapus_aset(kode)
        except InventarisError as e:
            messagebox.showwarning("Gagal Menghapus", str(e))
        except Exception as e:
            messagebox.showerror("Error Sistem", f"Terjadi kesalahan: {e}")
        else:
            messagebox.showinfo("Sukses", f"Data '{kode.upper()}' berhasil dihapus.")
            self._bersihkan_form()
            self._muat_data_tabel()
        finally:
            self.update_idletasks()

    def _muat_data_tabel(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        daftar_aset = self.db.muat_semua_aset()
        for aset in daftar_aset:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    aset.kode_aset,
                    aset.nama,
                    aset.kategori(),
                    f"Rp{aset.harga_awal:,.0f}",
                    aset.tahun_beli,
                    aset.stok,
                    f"Rp{aset.hitung_nilai_sekarang():,.0f}",
                    aset.aturan_peminjaman(),
                ),
            )
        self.label_status.config(text=f"Total aset tersimpan: {len(daftar_aset)} item.")

    def _pilih_baris(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        kode = values[0]
        aset = self.db.indeks_aset.get(kode)
        if aset:
            self.entry_kode.delete(0, tk.END)
            self.entry_kode.insert(0, aset.kode_aset)
            self.entry_nama.delete(0, tk.END)
            self.entry_nama.insert(0, aset.nama)
            self.combo_kategori.set(aset.kategori())
            self.entry_harga.delete(0, tk.END)
            self.entry_harga.insert(0, str(int(aset.harga_awal)))
            self.entry_tahun.delete(0, tk.END)
            self.entry_tahun.insert(0, str(aset.tahun_beli))
            self.entry_stok.delete(0, tk.END)
            self.entry_stok.insert(0, str(aset.stok))

    def _bersihkan_form(self):
        self.entry_kode.delete(0, tk.END)
        self.entry_nama.delete(0, tk.END)
        self.combo_kategori.current(0)
        self.entry_harga.delete(0, tk.END)
        self.entry_tahun.delete(0, tk.END)
        self.entry_stok.delete(0, tk.END)


if __name__ == "__main__":
    app = AplikasiInventaris()
    app.mainloop()
