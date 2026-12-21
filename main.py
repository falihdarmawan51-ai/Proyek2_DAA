"""Menu utama untuk menjalankan empat algoritma Proyek 2 DAA."""
from pathlib import Path
import subprocess
import sys

PROJECT_DIR = Path(__file__).resolve().parent

ALGORITHMS = {
    "1": ("Divide and Conquer (Pencarian Rute)", "01_divide_conquer_route.py"),
    "2": ("Greedy / Dijkstra (Pencarian Rute)", "02_greedy_dijkstra_route.py"),
    "3": ("Dynamic Programming (Pemilihan Barang)", "03_dynamic_programming_knapsack.py"),
    "4": ("Backtracking + Branch and Bound (Pemilihan Barang)", "04_backtracking_knapsack.py"),
}


def run_algorithm(script_name):
    script_path = PROJECT_DIR / script_name
    if not script_path.is_file():
        print(f"File tidak ditemukan: {script_name}")
        return

    print("\n" + "=" * 60)
    print(f"Menjalankan: {script_name}")
    print("=" * 60)
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_DIR,
        check=False,
    )
    if result.returncode == 0:
        print("\nProgram selesai dengan sukses.")
    else:
        print(f"\nProgram berhenti dengan kode error {result.returncode}.")
        print("Pastikan library terpasang dan file CSV ada di folder data.")


def main():
    while True:
        print("\n==============================================")
        print("       PROYEK 2 - DESIGN AND ANALYSIS")
        print("==============================================")
        for key, (name, _) in ALGORITHMS.items():
            print(f"{key}. {name}")
        print("5. Jalankan semua algoritma")
        print("0. Keluar")

        choice = input("\nPilih algoritma (0-5): ").strip()

        if choice == "0":
            print("Program selesai. Terima kasih!")
            break
        elif choice in ALGORITHMS:
            run_algorithm(ALGORITHMS[choice][1])
        elif choice == "5":
            for _, script_name in ALGORITHMS.values():
                run_algorithm(script_name)
        else:
            print("Pilihan tidak valid. Masukkan angka 0 sampai 5.")


if __name__ == "__main__":
    main()
