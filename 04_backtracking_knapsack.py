"""
04 - Backtracking + Branch and Bound untuk 0/1 Knapsack.
Program mencoba pilihan ambil/tidak ambil barang.
Cabang yang melebihi kapasitas atau tidak mungkin mengalahkan solusi terbaik
akan dipangkas (pruning). Implementasi iteratif menghindari rekursi dalam.
"""
from bisect import bisect_right
import pandas as pd

ITEMS_FILE = "data/disaster_allocation_items_S5_2000(1).csv"
NUMBER_OF_ITEMS = 2000
TRUCK_CAPACITY = 20000


def backtracking_branch_and_bound(data, capacity):
    # Rasio urgency per kg tinggi diproses lebih dahulu.
    items = sorted(
        zip(data["weight_kg"].astype(int), data["urgency_value"].astype(int)),
        key=lambda item: item[1] / item[0],
        reverse=True
    )
    n = len(items)

    # Prefix sum untuk menghitung batas atas fractional knapsack dengan cepat.
    prefix_weight = [0]
    prefix_value = [0]
    for weight, value in items:
        prefix_weight.append(prefix_weight[-1] + weight)
        prefix_value.append(prefix_value[-1] + value)

    # Solusi awal greedy yang selalu feasible.
    remaining = capacity
    best_value = 0
    for weight, value in items:
        if weight <= remaining:
            remaining -= weight
            best_value += value

    # Stack berisi (indeks barang, berat sekarang, nilai sekarang).
    stack = [(0, 0, 0)]
    visited = 0
    pruned = 0

    while stack:
        index, current_weight, current_value = stack.pop()
        visited += 1
        best_value = max(best_value, current_value)

        if index == n:
            continue

        remaining_capacity = capacity - current_weight

        # Batas atas: isi sisa kapasitas secara fraksional berdasarkan rasio.
        target_weight = prefix_weight[index] + remaining_capacity
        end = bisect_right(
            prefix_weight, target_weight, index + 1, n + 1
        ) - 1

        upper_bound = current_value + prefix_value[end] - prefix_value[index]
        if end < n:
            next_weight, next_value = items[end]
            upper_bound += (
                (target_weight - prefix_weight[end])
                * next_value / next_weight
            )

        if upper_bound <= best_value:
            pruned += 1
            continue

        weight, value = items[index]

        # Cabang tidak mengambil barang.
        stack.append((index + 1, current_weight, current_value))

        # Cabang mengambil barang jika berat masih muat.
        if current_weight + weight <= capacity:
            stack.append((
                index + 1,
                current_weight + weight,
                current_value + value
            ))

    return best_value, visited, pruned


def main():
    data = pd.read_csv(ITEMS_FILE).head(NUMBER_OF_ITEMS)
    best_value, visited, pruned = backtracking_branch_and_bound(
        data, TRUCK_CAPACITY
    )

    print("=== BACKTRACKING + BRANCH AND BOUND ===")
    print(f"Jumlah barang        : {len(data)}")
    print(f"Kapasitas truk       : {TRUCK_CAPACITY} kg")
    print(f"Urgency maksimum     : {best_value}")
    print(f"Node pencarian       : {visited}")
    print(f"Cabang dipangkas     : {pruned}")


if __name__ == "__main__":
    main()
