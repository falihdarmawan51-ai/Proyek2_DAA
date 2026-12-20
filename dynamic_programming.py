"""Dynamic Programming untuk masalah 0/1 Knapsack."""
import numpy as np
from allocation_utils import prepare_items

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


