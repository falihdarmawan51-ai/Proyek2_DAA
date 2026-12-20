"""PROYEK 2 - Algoritma Rute dan Alokasi Bantuan
Jalankan: python main.py
Dataset CSV dibuat otomatis di folder data/ jika belum tersedia.
Hasil benchmark disimpan ke folder hasil/.
"""

from __future__ import annotations
import csv
import heapq
import math
import random
import time
import tracemalloc
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RESULT_DIR = ROOT / "hasil"
DATA_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)
RNG_SEED = 20261220

# ------------------------- 1. MEMBUAT DATASET -------------------------
def generate_datasets(force: bool = False) -> None:
    """Membuat 5.000 simpul, 50.000 jalur, dan 2.000 barang sintetis."""
    rng = random.Random(RNG_SEED)
    nodes_file = DATA_DIR / "disaster_routing_nodes_L5_5000.csv"
    edges_file = DATA_DIR / "disaster_routing_edges_L5_50000.csv"
    items_file = DATA_DIR / "disaster_allocation_items_S5_2000.csv"
    if not force and nodes_file.exists() and edges_file.exists() and items_file.exists():
        print("Dataset sudah ada, tidak dibuat ulang.")
        return

    n_nodes = 5000
    zone_size = 100
    with nodes_file.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["node_id", "x", "y", "zone_id", "node_type"])
        for node in range(n_nodes):
            zone = node // zone_size
            w.writerow([node, round(rng.uniform(0, 1000), 3), round(rng.uniform(0, 1000), 3), zone,
                        "posko" if node % 100 == 99 else "simpul"])

    edges = set()
    # Rantai di setiap zona menjamin seluruh simpul dalam zona terhubung.
    for u in range(n_nodes - 1):
        # Koneksi berurutan di dalam zona dan satu jembatan antar-zona.
        edges.add((u, u + 1))
    # Tambahkan jalur lokal acak sampai tepat 50.000 edge.
    while len(edges) < 50000:
        u = rng.randrange(n_nodes)
        zone_start = (u // zone_size) * zone_size
        v = rng.randrange(zone_start, min(zone_start + zone_size, n_nodes))
        if u != v:
            edges.add((min(u, v), max(u, v)))
    with edges_file.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["u", "v", "cost"])
        for u, v in sorted(edges):
            w.writerow([u, v, round(rng.uniform(1, 30), 3)])

    with items_file.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "item_name", "weight_kg", "urgency_value", "mandatory", "forbidden"])
        for i in range(2000):
            mandatory = 1 if i in (0, 1) else 0
            forbidden = 1 if i % 97 == 0 and i not in (0, 1) else 0
            w.writerow([i, f"Bantuan_{i+1}", rng.randint(1, 150), rng.randint(10, 500), mandatory, forbidden])
    print("Dataset berhasil dibuat:")
    print(f"- {nodes_file.name}: 5.000 simpul")
    print(f"- {edges_file.name}: 50.000 jalur")
    print(f"- {items_file.name}: 2.000 barang")


def read_nodes(limit: Optional[int] = None) -> Dict[int, dict]:
    result = {}
    with (DATA_DIR / "disaster_routing_nodes_L5_5000.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            node_id = int(row["node_id"])
            if limit is not None and node_id >= limit:
                continue
            result[node_id] = {"zone_id": int(row["zone_id"])}
    return result


def read_graph(node_limit: int) -> Tuple[Dict[int, List[Tuple[int, float]]], Dict[int, int]]:
    nodes = read_nodes(node_limit)
    graph = {node: [] for node in nodes}
    with (DATA_DIR / "disaster_routing_edges_L5_50000.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            u, v = int(row["u"]), int(row["v"])
            if u in graph and v in graph:
                cost = float(row["cost"])
                graph[u].append((v, cost))
                graph[v].append((u, cost))
    return graph, {node: data["zone_id"] for node, data in nodes.items()}


def read_items(limit: int) -> List[dict]:
    items = []
    with (DATA_DIR / "disaster_allocation_items_S5_2000.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if len(items) >= limit:
                break
            items.append({"id": int(row["item_id"]), "name": row["item_name"],
                          "weight": int(row["weight_kg"]), "value": int(row["urgency_value"]),
                          "mandatory": bool(int(row["mandatory"])),
                          "forbidden": bool(int(row["forbidden"]))})
    return items

# ------------------------- 2. ALGORITMA RUTE -------------------------
def dijkstra(graph: Dict[int, List[Tuple[int, float]]], source: int, target: int):
    """Greedy: selalu mengambil simpul dengan jarak sementara terkecil."""
    dist = {source: 0.0}
    parent = {}
    queue = [(0.0, source)]
    while queue:
        current_dist, u = heapq.heappop(queue)
        if current_dist != dist.get(u, math.inf):
            continue
        if u == target:
            break
        for v, cost in graph.get(u, []):
            candidate = current_dist + cost
            if candidate < dist.get(v, math.inf):
                dist[v] = candidate
                parent[v] = u
                heapq.heappush(queue, (candidate, v))
    if target not in dist:
        return math.inf, []
    path = [target]
    while path[-1] != source:
        path.append(parent[path[-1]])
    path.reverse()
    return dist[target], path


def divide_conquer_route(graph, zones, source: int, target: int, leaf_zone_count: int = 1):
    """D&C: pecah graf berdasarkan zona, selesaikan subgraf, lalu gabungkan.

    Setiap zona dikompresi menjadi graf terminal: simpul yang menjadi ujung
    jalur lintas-zona, ditambah source/target. Jarak terpendek antarterminal
    dihitung di dalam zona. Graf hasil kompresi digabung dan dicari rutenya.
    Ini merupakan pendekatan D&C untuk data yang dipartisi per zona.
    """
    zone_ids = sorted(set(zones.values()))
    # Divide: pembagian zona dilakukan rekursif hingga ukuran daun tercapai.
    leaves = []
    def split_zone_list(part):
        if len(part) <= leaf_zone_count:
            leaves.append(part)
            return
        middle = len(part) // 2
        split_zone_list(part[:middle])
        split_zone_list(part[middle:])
    split_zone_list(zone_ids)

    zone_of = zones
    terminals_by_leaf = []
    node_to_leaf = {}
    for leaf_index, leaf_zones in enumerate(leaves):
        leaf_nodes = {n for n, z in zone_of.items() if z in leaf_zones}
        terminals = set()
        for u in leaf_nodes:
            for v, _ in graph[u]:
                if v not in leaf_nodes:
                    terminals.add(u)
        if source in leaf_nodes: terminals.add(source)
        if target in leaf_nodes: terminals.add(target)
        terminals_by_leaf.append((leaf_nodes, sorted(terminals)))
        for node in leaf_nodes:
            node_to_leaf[node] = leaf_index

    # Merge: graf kompresi menyimpan jalur lokal dan koneksi lintas-zona.
    reduced = {}
    reduced_parent_path = {}
    def add_reduced_edge(a, b, cost, original_path):
        reduced.setdefault(a, []).append((b, cost))
        reduced_parent_path[(a, b)] = original_path

    for leaf_nodes, terminals in terminals_by_leaf:
        # Jalankan Dijkstra lokal dari setiap terminal ke terminal lainnya.
        for start in terminals:
            local_graph = {u: [(v, c) for v, c in graph[u] if v in leaf_nodes] for u in leaf_nodes}
            local_dist = {start: 0.0}
            local_parent = {}
            pq = [(0.0, start)]
            while pq:
                d, u = heapq.heappop(pq)
                if d != local_dist.get(u, math.inf): continue
                for v, c in local_graph[u]:
                    nd = d + c
                    if nd < local_dist.get(v, math.inf):
                        local_dist[v] = nd
                        local_parent[v] = u
                        heapq.heappush(pq, (nd, v))
            for end in terminals:
                if end == start or end not in local_dist: continue
                p = [end]
                while p[-1] != start:
                    p.append(local_parent[p[-1]])
                p.reverse()
                add_reduced_edge(start, end, local_dist[end], p)

    # Semua edge asli lintas daun ikut dimasukkan saat proses penggabungan.
    for u in graph:
        for v, cost in graph[u]:
            if node_to_leaf[u] != node_to_leaf[v]:
                add_reduced_edge(u, v, cost, [u, v])

    total, reduced_path = dijkstra(reduced, source, target)
    if not reduced_path:
        return math.inf, []
    # Bentuk kembali rute asli dari potongan-potongan jalur hasil kompresi.
    full_path = []
    for a, b in zip(reduced_path, reduced_path[1:]):
        segment = reduced_parent_path[(a, b)]
        full_path.extend(segment if not full_path else segment[1:])
    return total, full_path or [source]

# ------------------------- 3. ALGORITMA PEMILIHAN BARANG -------------------------
def prepare_items(items, capacity):
    """Cek barang wajib/terlarang sebelum optimasi barang biasa."""
    mandatory = [x for x in items if x["mandatory"] and not x["forbidden"]]
    if any(x["forbidden"] and x["mandatory"] for x in items):
        raise ValueError("Ada barang yang sekaligus mandatory dan forbidden.")
    base_weight = sum(x["weight"] for x in mandatory)
    base_value = sum(x["value"] for x in mandatory)
    if base_weight > capacity:
        raise ValueError("Total berat barang wajib melebihi kapasitas truk.")
    optional = [x for x in items if not x["mandatory"] and not x["forbidden"]]
    return mandatory, optional, base_weight, base_value


def dynamic_programming(items, capacity):
    """0/1 Knapsack DP dengan array NumPy dan tabel keputusan.

    Rumus: DP[i][w] = max(DP[i-1][w], value_i + DP[i-1][w-weight_i]).
    Nilai DP disimpan sebagai satu baris karena hanya baris sebelumnya yang
    dibutuhkan; tabel keputusan 0/1 dipakai untuk menyusun kembali pilihan.
    """
    mandatory, optional, base_weight, base_value = prepare_items(items, capacity)
    remaining = capacity - base_weight
    dp = np.zeros(remaining + 1, dtype=np.int64)
    take = np.zeros((len(optional), remaining + 1), dtype=np.uint8)
    for i, item in enumerate(optional):
        wt, val = item["weight"], item["value"]
        if wt > remaining:
            continue
        # Vectorisasi mempercepat pengisian satu baris DP untuk kapasitas besar.
        candidate = dp[:-wt] + val
        mask = candidate > dp[wt:]
        dp[wt:][mask] = candidate[mask]
        take[i, wt:] = mask
    w = int(np.argmax(dp))
    best_optional_value = int(dp[w])
    chosen = list(mandatory)
    for i in range(len(optional) - 1, -1, -1):
        if take[i, w]:
            chosen.append(optional[i])
            w -= optional[i]["weight"]
    return base_value + best_optional_value, sum(x["weight"] for x in chosen), chosen


def backtracking(items, capacity, node_limit=250_000):
    """Backtracking Branch & Bound; pruning memakai batas atas fraksional."""
    mandatory, optional, base_weight, base_value = prepare_items(items, capacity)
    optional.sort(key=lambda x: x["value"] / x["weight"], reverse=True)
    best_value = base_value
    best_weight = base_weight
    best_choice = list(mandatory)
    current = []
    visited = 0
    max_depth = 0
    stopped = False

    def upper_bound(index, weight, value):
        bound = value
        room = capacity - weight
        for item in optional[index:]:
            if item["weight"] <= room:
                room -= item["weight"]
                bound += item["value"]
            else:
                bound += item["value"] * room / item["weight"]
                break
        return bound

    def search(index, weight, value):
        nonlocal best_value, best_weight, best_choice, visited, max_depth, stopped
        visited += 1
        max_depth = max(max_depth, index + 1)
        if visited >= node_limit or index >= 900:
            # Batas kedalaman menjaga rekursi tetap di bawah batas platform tugas.
            stopped = True
            return
        if value > best_value:
            best_value, best_weight = value, weight
            best_choice = list(mandatory) + current.copy()
        if index >= len(optional) or upper_bound(index, weight, value) <= best_value:
            return
        item = optional[index]
        # Cabang 1: ambil barang jika kapasitas masih cukup.
        if weight + item["weight"] <= capacity:
            current.append(item)
            search(index + 1, weight + item["weight"], value + item["value"])
            current.pop()
        # Cabang 2: jangan ambil barang.
        search(index + 1, weight, value)

    search(0, base_weight, base_value)
    return best_value, best_weight, best_choice, visited, stopped, max_depth

# ------------------------- 4. PENGUKURAN -------------------------
def measure(function):
    tracemalloc.start()
    start = time.perf_counter()
    result = function()
    elapsed_ms = (time.perf_counter() - start) * 1000
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, elapsed_ms, peak_bytes / (1024 * 1024)


def save_csv(filename, rows, headers):
    with (RESULT_DIR / filename).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def run_benchmarks():
    route_sizes = [("Kecil", 50), ("Sedang", 250), ("Besar", 1000), ("Ekstrim", 5000)]
    item_sizes = [("Kecil", 15, 150), ("Sedang", 100, 1000), ("Besar", 500, 5000), ("Ekstrim", 2000, 20000)]
    route_rows, item_rows = [], []
    print("\n=== PENGUJIAN RUTE ===")
    for label, n in route_sizes:
        graph, zones = read_graph(n)
        source, target = 0, n - 1
        for name, fn in [
            ("Divide and Conquer", lambda: divide_conquer_route(graph, zones, source, target)),
            ("Greedy - Dijkstra", lambda: dijkstra(graph, source, target)),
        ]:
            (cost, path), ms, mb = measure(fn)
            row = {"algoritma": name, "ukuran_data": label, "jumlah_node": n,
                   "waktu_ms": round(ms, 3), "memori_mb": round(mb, 4),
                   "kedalaman_rekursi": "log2(jumlah zona)" if name.startswith("Divide") else 0,
                   "nilai_cost": round(cost, 3) if math.isfinite(cost) else "tidak ditemukan",
                   "jumlah_node_rute": len(path), "layak_komputer_10s": ms <= 10000,
                   "layak_hp_500ms_64mb": ms <= 500 and mb <= 64}
            route_rows.append(row)
            print(f"{name:20s} {label:8s}: {ms:9.3f} ms | {mb:7.3f} MB | cost={row['nilai_cost']}")

    print("\n=== PENGUJIAN PEMILIHAN BARANG ===")
    for label, count, capacity in item_sizes:
        items = read_items(count)
        (value, weight, chosen), ms, mb = measure(lambda: dynamic_programming(items, capacity))
        item_rows.append({"algoritma": "Dynamic Programming", "ukuran_data": label,
                          "jumlah_barang": count, "kapasitas_kg": capacity,
                          "waktu_ms": round(ms, 3), "memori_mb": round(mb, 4),
                          "kedalaman_rekursi": 0, "urgency_value": value, "berat_terpakai_kg": weight,
                          "jumlah_barang_terpilih": len(chosen), "status": "Selesai",
                          "layak_komputer_10s": ms <= 10000,
                          "layak_hp_500ms_64mb": ms <= 500 and mb <= 64})
        print(f"DP                  {label:8s}: {ms:9.3f} ms | {mb:7.3f} MB | value={value}")

        (value, weight, chosen, visited, stopped, max_depth), ms, mb = measure(
            lambda: backtracking(items, capacity, node_limit=250_000))
        item_rows.append({"algoritma": "Backtracking", "ukuran_data": label,
                          "jumlah_barang": count, "kapasitas_kg": capacity,
                          "waktu_ms": round(ms, 3), "memori_mb": round(mb, 4),
                          "kedalaman_rekursi": max_depth, "jumlah_node_dikunjungi": visited,
                          "urgency_value": value, "berat_terpakai_kg": weight,
                          "jumlah_barang_terpilih": len(chosen),
                          "status": "Dihentikan batas pencarian/kedalaman (solusi terbaik sementara)" if stopped else "Selesai",
                          "layak_komputer_10s": ms <= 10000,
                          "layak_hp_500ms_64mb": ms <= 500 and mb <= 64 and not stopped})
        print(f"Backtracking        {label:8s}: {ms:9.3f} ms | {mb:7.3f} MB | value={value} | depth={max_depth} | visited={visited} | stopped={stopped}")

    save_csv("hasil_rute.csv", route_rows, list(route_rows[0].keys()))
    save_csv("hasil_barang.csv", item_rows, list(dict.fromkeys(k for row in item_rows for k in row)))
    print("\nHasil tersimpan di folder hasil/: hasil_rute.csv dan hasil_barang.csv")
    write_summary(route_rows, item_rows)


def write_summary(route_rows, item_rows):
    lines = ["RINGKASAN PENGUJIAN PROYEK 2", "Dataset sintetis dengan seed tetap: 20261220", ""]
    lines.append("RUTE:")
    for r in route_rows:
        lines.append(f"{r['algoritma']} | {r['ukuran_data']} | {r['waktu_ms']} ms | {r['memori_mb']} MB | cost={r['nilai_cost']} | HP={r['layak_hp_500ms_64mb']}")
    lines += ["", "PEMILIHAN BARANG:"]
    for r in item_rows:
        lines.append(f"{r['algoritma']} | {r['ukuran_data']} | {r['waktu_ms']} ms | {r['memori_mb']} MB | urgency={r['urgency_value']} | status={r['status']} | HP={r['layak_hp_500ms_64mb']}")
    (RESULT_DIR / "ringkasan_pengujian.txt").write_text("\n".join(lines), encoding="utf-8")


def main():
    print("PROYEK 2 - ROUTING DAN ALOKASI BANTUAN")
    generate_datasets()
    run_benchmarks()
    print("\nSelesai. Buka folder hasil untuk melihat hasil pengujian.")

if __name__ == "__main__":
    main()
