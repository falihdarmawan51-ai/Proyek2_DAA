"""
03 - Dynamic Programming untuk 0/1 Knapsack.
Setiap barang hanya boleh dipilih satu kali.
Tujuan: memaksimalkan urgency_value tanpa melewati kapasitas berat truk.
"""
import pandas as pd
import numpy as np

ITEMS_FILE = "data/disaster_allocation_items_S5_2000(1).csv"
NUMBER_OF_ITEMS = 2000
TRUCK_CAPACITY = 20000


def knapsack_dynamic_programming(weights, values, capacity):
    # dp[w] = nilai urgency maksimum untuk kapasitas maksimum w.
    dp = np.zeros(capacity + 1, dtype=np.int64)

    for weight, value in zip(weights, values):
        if weight > capacity:
            continue

        # Iterasi menurun memastikan barang tidak dipakai lebih dari satu kali.
        # Operasi NumPy melakukan pembaruan kapasitas secara sekaligus.
        dp[weight:] = np.maximum(
            dp[weight:],
            dp[:-weight] + value
        )

    return int(dp[capacity])


def main():
    data = pd.read_csv(ITEMS_FILE).head(NUMBER_OF_ITEMS)
    weights = data["weight_kg"].astype(int).tolist()
    values = data["urgency_value"].astype(int).tolist()

    best_value = knapsack_dynamic_programming(
        weights, values, TRUCK_CAPACITY
    )

    print("=== DYNAMIC PROGRAMMING: PEMILIHAN BARANG ===")
    print(f"Jumlah barang       : {len(data)}")
    print(f"Kapasitas truk      : {TRUCK_CAPACITY} kg")
    print(f"Urgency maksimum    : {best_value}")
    print(f"Total berat tersedia: {sum(weights)} kg")


if __name__ == "__main__":
    main()
