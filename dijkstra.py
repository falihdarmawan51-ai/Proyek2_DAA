"""Greedy Dijkstra: mencari rute terpendek."""
from __future__ import annotations
import heapq, math
from typing import Dict, List, Tuple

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


