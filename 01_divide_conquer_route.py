"""
01 - Divide and Conquer untuk pencarian rute.
Ide:
1. Bangun graf berarah dari kolom u, v, cost.
2. Hitung jarak dari sumber dan jarak menuju tujuan.
3. Bagi kandidat simpul pertemuan menjadi dua bagian secara rekursif.
4. Pilih simpul dengan nilai dist(sumber, x) + dist(x, tujuan) terkecil.

Catatan: Dijkstra dipakai untuk menghitung jarak submasalah karena cost tidak negatif.
Pembagian rekursif diterapkan pada himpunan kandidat simpul pertemuan.
"""
import heapq
import pandas as pd

NODES_FILE = "data/disaster_routing_nodes_L5_5000(1).csv"
EDGES_FILE = "data/disaster_routing_edges_L5_50000(1).csv"
SOURCE = 0


def build_graph(edges, number_of_nodes):
    graph = [[] for _ in range(number_of_nodes)]
    reverse_graph = [[] for _ in range(number_of_nodes)]

    for u, v, cost in edges[["u", "v", "cost"]].itertuples(index=False, name=None):
        u, v, cost = int(u), int(v), float(cost)
        graph[u].append((v, cost))
        reverse_graph[v].append((u, cost))

    return graph, reverse_graph


def dijkstra_all(graph, source):
    """Menghitung jarak minimum dari source ke semua simpul."""
    distance = [float("inf")] * len(graph)
    previous = [-1] * len(graph)
    distance[source] = 0
    queue = [(0, source)]

    while queue:
        current_cost, u = heapq.heappop(queue)
        if current_cost != distance[u]:
            continue

        for v, edge_cost in graph[u]:
            new_cost = current_cost + edge_cost
            if new_cost < distance[v]:
                distance[v] = new_cost
                previous[v] = u
                heapq.heappush(queue, (new_cost, v))

    return distance, previous


def dijkstra_to_target(reverse_graph, target):
    """Jarak setiap simpul menuju target dihitung lewat graf terbalik."""
    distance, next_node = dijkstra_all(reverse_graph, target)
    return distance, next_node


def divide_and_conquer_minimum(candidates, dist_from_source, dist_to_target):
    """Membagi kandidat menjadi dua sampai tersisa satu kandidat."""
    if len(candidates) == 1:
        node = candidates[0]
        return node, dist_from_source[node] + dist_to_target[node]

    middle = len(candidates) // 2
    left_best = divide_and_conquer_minimum(
        candidates[:middle], dist_from_source, dist_to_target
    )
    right_best = divide_and_conquer_minimum(
        candidates[middle:], dist_from_source, dist_to_target
    )
    return left_best if left_best[1] <= right_best[1] else right_best


def reconstruct_route(source, target, previous, next_node):
    """Menggabungkan jalur source ke meeting point dan meeting point ke target."""
    dist_from_source = []
    node = target
    while node != -1:
        dist_from_source.append(node)
        if node == source:
            break
        node = previous[node]

    if not dist_from_source or dist_from_source[-1] != source:
        return []

    return dist_from_source[::-1]


def choose_target(nodes, distance_from_source):
    """Memilih simpul terjangkau dengan demand terbesar (selain sumber)."""
    reachable = [
        (int(row.node_id), int(row.demand))
        for row in nodes.itertuples(index=False)
        if int(row.node_id) != SOURCE
        and distance_from_source[int(row.node_id)] < float("inf")
    ]
    if not reachable:
        raise ValueError("Tidak ada node tujuan yang terjangkau dari node 0.")
    return max(reachable, key=lambda item: (item[1], -item[0]))[0]


def main():
    nodes = pd.read_csv(NODES_FILE)
    edges = pd.read_csv(EDGES_FILE)
    graph, reverse_graph = build_graph(edges, len(nodes))

    dist_source, previous = dijkstra_all(graph, SOURCE)
    target = choose_target(nodes, dist_source)
    dist_target, next_node = dijkstra_to_target(reverse_graph, target)

    candidates = [
        node for node in range(len(graph))
        if dist_source[node] < float("inf") and dist_target[node] < float("inf")
    ]
    meeting_node, best_cost = divide_and_conquer_minimum(
        candidates, dist_source, dist_target
    )

    # Rute terpendek diperoleh dari predecessor sumber ke tujuan.
    route = reconstruct_route(SOURCE, target, previous, next_node)

    print("=== DIVIDE AND CONQUER: RUTE ===")
    print(f"Node sumber       : {SOURCE}")
    print(f"Node tujuan       : {target}")
    print(f"Demand tujuan     : {int(nodes.loc[nodes.node_id == target, 'demand'].iloc[0])}")
    print(f"Simpul pertemuan  : {meeting_node}")
    print(f"Total cost minimum: {best_cost:.3f}")
    print(f"Jumlah simpul rute: {len(route)}")
    print(f"Rute              : {route}")


if __name__ == "__main__":
    main()
