"""PROYEK 2 DAA. Jalankan dengan: python main.py"""
from __future__ import annotations
import csv, math, random, time, tracemalloc
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dijkstra import dijkstra
from divide_conquer import divide_conquer_route
from dynamic_programming import dynamic_programming
from backtracking import backtracking

ROOT = Path(__file__).resolve().parent


DATA_DIR = ROOT / "data"


RESULT_DIR = ROOT / "hasil"


DATA_DIR.mkdir(exist_ok=True)


RESULT_DIR.mkdir(exist_ok=True)


RNG_SEED = 20261220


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


