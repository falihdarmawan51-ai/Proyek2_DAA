# Proyek 2 - Design and Analysis of Algorithms

Repository ini berisi empat implementasi algoritma untuk membantu masalah logistik bencana:
pencarian rute pengiriman dan pemilihan barang bantuan.

## Struktur folder

```text
Proyek2_DAA/
├── data/
│   ├── disaster_routing_nodes_L5_5000(1).csv
│   ├── disaster_routing_edges_L5_50000(1).csv
│   └── disaster_allocation_items_S5_2000(1).csv
├── main.py
├── 01_divide_conquer_route.py
├── 02_greedy_dijkstra_route.py
├── 03_dynamic_programming_knapsack.py
├── 04_backtracking_knapsack.py
├── requirements.txt
└── README.md
```

## Persiapan

Pastikan Python 3.10 atau lebih baru telah terpasang. Buka terminal pada folder repository, lalu jalankan:

```bash
python -m pip install -r requirements.txt
```

Letakkan ketiga file CSV di dalam folder `data` dengan nama yang sama seperti pada struktur di atas.

## Cara menjalankan program

Cara paling mudah adalah menjalankan menu utama. Menu ini memungkinkan kamu memilih algoritma yang ingin dijalankan.

```bash
python main.py
```

Pilih nomor 1 sampai 4 untuk menjalankan satu algoritma, nomor 5 untuk menjalankan semuanya, atau 0 untuk keluar.

Kamu juga bisa menjalankan setiap algoritma secara langsung agar hasilnya mudah dipahami:

```bash
python 01_divide_conquer_route.py
python 02_greedy_dijkstra_route.py
python 03_dynamic_programming_knapsack.py
python 04_backtracking_knapsack.py
```

## Penjelasan singkat

1. **Divide and Conquer (Rute)**  
   Membagi kandidat simpul pertemuan menjadi dua bagian secara rekursif. Jarak dari sumber dan menuju tujuan dihitung menggunakan Dijkstra, lalu kandidat dengan total biaya terkecil dipilih.

2. **Greedy / Dijkstra (Rute)**  
   Memilih simpul dengan total biaya sementara terkecil menggunakan priority queue. Dijkstra menghasilkan rute minimum jika semua cost tidak negatif.

3. **Dynamic Programming (Barang)**  
   Menyelesaikan masalah 0/1 Knapsack dengan menyimpan hasil submasalah pada array DP satu dimensi.

4. **Backtracking + Branch and Bound (Barang)**  
   Mencoba pilihan mengambil atau tidak mengambil barang. Cabang yang tidak layak atau tidak dapat mengalahkan solusi terbaik dipangkas. Implementasi memakai stack agar tidak mengalami batas kedalaman rekursi.

## Kolom CSV yang digunakan

- `nodes`: `node_id`, `demand`
- `edges`: `u`, `v`, `cost`
- `items`: `weight_kg`, `urgency_value`

## Catatan

- Node sumber rute adalah `node_id = 0`.
- Node tujuan dipilih otomatis sebagai node terjangkau dengan nilai `demand` terbesar.
- Kapasitas truk untuk pengujian utama adalah 20.000 kg.
- Algoritma rute menganggap edge berarah sesuai kolom `u` ke `v`.
- Hasil waktu eksekusi dapat berbeda antar komputer.
