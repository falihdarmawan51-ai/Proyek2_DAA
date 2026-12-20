# Proyek 2 - Algoritma Rute dan Alokasi Bantuan

## Persiapan di VS Code (Windows)
1. Ekstrak folder proyek.
2. Buka VS Code → **File → Open Folder** → pilih folder `Proyek2_Python_VSCode`.
3. Pastikan Python 3.10 atau lebih baru sudah terpasang. Ekstensi **Python** dari Microsoft disarankan.
4. Buka Terminal → New Terminal.
5. Pasang pustaka yang diperlukan:

```powershell
python -m pip install -r requirements.txt
```

6. Jalankan:

```powershell
python main.py
```

Jika perintah `python` tidak dikenali, coba `py main.py`.

## Apa yang dilakukan program?
- Membuat 3 CSV sintetis: 5.000 nodes, 50.000 edges, dan 2.000 items.
- Menguji Divide and Conquer dan Greedy/Dijkstra pada 50, 250, 1.000, dan 5.000 node.
- Menguji Dynamic Programming dan Backtracking pada 15, 100, 500, dan 2.000 barang.
- Mengukur waktu dengan `time.perf_counter()` dan memori puncak Python dengan `tracemalloc`.
- Menyimpan hasil ke folder `hasil/`.

## Catatan metodologi penting
- Dataset ini adalah **data sintetis/buatan**, bukan data lapangan. Seed acak dibuat tetap agar pengujian dapat diulang.
- D&C membagi graf berdasarkan zona, menghitung rute lokal antarsimpul perbatasan, lalu menggabungkan graf ringkas. Dijkstra dipakai pada submasalah lokal dan graf hasil penggabungan.
- Greedy menggunakan Dijkstra. Untuk bobot sisi non-negatif, Dijkstra menghasilkan rute dengan total cost minimum.
- DP menggunakan rumus 0/1 Knapsack. Implementasi memakai NumPy untuk mempercepat pengisian DP dan menyimpan satu baris nilai (space optimization), karena hanya baris sebelumnya yang dibutuhkan. Tabel keputusan disimpan untuk merekonstruksi barang terpilih.
- Backtracking menggunakan branch-and-bound, batas 250.000 node pencarian, dan batas kedalaman 900 agar pengujian ukuran besar tidak berjalan tanpa batas serta tidak melampaui batas rekursi tugas. Jika status menunjukkan proses dihentikan, hasilnya adalah solusi terbaik yang ditemukan sebelum batas, **bukan jaminan optimum global**.
- Nilai waktu dan memori tergantung spesifikasi laptop dan kondisi saat program dijalankan. Gunakan hasil CSV dari laptop sendiri untuk mengisi lembar asesmen; jangan menyalin angka dari perangkat lain.

## File hasil
- `hasil/hasil_rute.csv`
- `hasil/hasil_barang.csv`
- `hasil/ringkasan_pengujian.txt`

Jika ingin membuat ulang dataset, hapus tiga CSV di folder `data/` lalu jalankan ulang program.
