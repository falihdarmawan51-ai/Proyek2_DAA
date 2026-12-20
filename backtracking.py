"""Backtracking Branch and Bound untuk pemilihan barang."""
from allocation_utils import prepare_items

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


