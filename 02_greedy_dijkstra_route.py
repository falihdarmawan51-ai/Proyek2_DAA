"""
02 - Greedy (Dijkstra) untuk pencarian rute.
Dijkstra selalu memproses simpul dengan total cost sementara terkecil.
Algoritma ini tepat untuk graf dengan bobot/cost non-negatif.
"""
import heapq
import pandas as pd

NODES_FILE = "data/disaster_routing_nodes_L5_5000(1).csv"
EDGES_FILE = "data/disaster_routing_edges_L5_50000(1).csv"
SOURCE = 0


def build_graph(edges, number_of_nodes):
    graph = [[] for _ in range(number_of_nodes)]
    for u, v, cost in edges[["u", "v", "cost"]].itertuples(index=False, name=None):
        graph[int(u)].append((int(v), float(cost)))
    return graph


def choose_target(nodes, distance):
    """Tujuan adalah node terjangkau dengan demand terbesar."""
    options = [
        (int(row.node_id), int(row.demand))
        for row in nodes.itertuples(index=False)
        if int(row.node_id) != SOURCE and distance[int(row.node_id)] < float("inf")
    ]
    if not options:
        raise ValueError("Tidak ada node tujuan yang terjangkau dari node 0.")
    return max(options, key=lambda item: (item[1], -item[0]))[0]


def dijkstra(graph, source, target):
    distance = [float("inf")] * len(graph)
    previous = [-1] * len(graph)
    distance[source] = 0
    queue = [(0, source)]

    while queue:
        current_cost, u = heapq.heappop(queue)
        if current_cost != distance[u]:
            continue
        if u == target:
            break

        for v, edge_cost in graph[u]:
            new_cost = current_cost + edge_cost
            if new_cost < distance[v]:
                distance[v] = new_cost
                previous[v] = u
                heapq.heappush(queue, (new_cost, v))

    route = []
    node = target
    while node != -1:
        route.append(node)
        if node == source:
            break
        node = previous[node]

    if not route or route[-1] != source:
        return [], float("inf")

    return route[::-1], distance[target]


def main():
    nodes = pd.read_csv(NODES_FILE)
    edges = pd.read_csv(EDGES_FILE)
    graph = build_graph(edges, len(nodes))

    # Satu pencarian awal untuk memilih tujuan dengan demand terbesar yang terjangkau.
    all_distances = [float("inf")] * len(graph)
    all_distances[SOURCE] = 0
    queue = [(0, SOURCE)]
    while queue:
        cost, u = heapq.heappop(queue)
        if cost != all_distances[u]:
            continue
        for v, edge_cost in graph[u]:
            new_cost = cost + edge_cost
            if new_cost < all_distances[v]:
                all_distances[v] = new_cost
                heapq.heappush(queue, (new_cost, v))

    target = choose_target(nodes, all_distances)
    route, total_cost = dijkstra(graph, SOURCE, target)

    print("=== GREEDY / DIJKSTRA: RUTE ===")
    print(f"Node sumber       : {SOURCE}")
    print(f"Node tujuan       : {target}")
    print(f"Total cost minimum: {total_cost:.3f}")
    print(f"Jumlah simpul rute: {len(route)}")
    print(f"Rute              : {route}")


if __name__ == "__main__":
    main()
