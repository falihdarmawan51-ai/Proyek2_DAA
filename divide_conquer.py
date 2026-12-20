"""Divide and Conquer: membagi graf berdasarkan zona."""
from __future__ import annotations
import heapq, math
from typing import Dict, List, Tuple
from dijkstra import dijkstra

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


