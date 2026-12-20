"""Validasi barang wajib dan terlarang."""

def prepare_items(items, capacity):
    """Cek barang wajib/terlarang sebelum optimasi barang biasa."""
    mandatory = [x for x in items if x["mandatory"] and not x["forbidden"]]
    if any(x["forbidden"] and x["mandatory"] for x in items):
        raise ValueError("Ada barang yang sekaligus mandatory dan forbidden.")
    base_weight = sum(x["weight"] for x in mandatory)
    base_value = sum(x["value"] for x in mandatory)
    if base_weight > capacity:
        raise ValueError("Total berat barang wajib melebihi kapasitas truk.")
    optional = [x for x in items if not x["mandatory"] and not x["forbidden"]]
    return mandatory, optional, base_weight, base_value


