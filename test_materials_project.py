"""
test_materials_project.py — Simple demo of the Materials Project API.

Reads API key from ~/.mpkey, then runs a few example queries to demonstrate
property-based search capabilities.

Prerequisites:
    pip install mp-api
    echo "your_key_here" > ~/.mpkey
"""

import os
from pathlib import Path
from mp_api.client import MPRester

# ── Load API key ──────────────────────────────────────────────────────────────
key_path = Path.home() / ".mpkey"
if not key_path.exists():
    raise FileNotFoundError(f"API key file not found at {key_path}")

API_KEY = key_path.read_text().strip()
print(f"Loaded API key from {key_path} ({len(API_KEY)} chars)")
print()

with MPRester(API_KEY) as mpr:

    # ── Query 1: Look up a specific material (Silicon, mp-149) ────────────
    print("=" * 60)
    print("Query 1: Silicon (mp-149)")
    print("=" * 60)
    si = mpr.summary.get_data_by_id("mp-149")
    print(f"  Formula:        {si.formula_pretty}")
    print(f"  Crystal system: {si.symmetry.crystal_system}")
    print(f"  Space group:    {si.symmetry.symbol}")
    print(f"  Band gap:       {si.band_gap} eV")
    print(f"  Formation E:    {si.formation_energy_per_atom:.4f} eV/atom")
    print(f"  Is stable:      {si.is_stable}")
    print()

    # ── Query 2: Search for materials by elements and band gap ────────────
    print("=" * 60)
    print("Query 2: Titanium oxides with band gap 2.5–4.0 eV")
    print("=" * 60)
    docs = mpr.summary.search(
        elements=["Ti", "O"],
        num_elements=2,
        band_gap=(2.5, 4.0),
        fields=["material_id", "formula_pretty", "band_gap", "symmetry_symbol"]
    )
    print(f"  Found {len(docs)} materials:")
    for d in docs[:10]:
        print(f"    {d.material_id}  {d.formula_pretty:<10}  "
              f"gap={d.band_gap:.2f} eV  {d.symmetry_symbol}")
    if len(docs) > 10:
        print(f"    ... and {len(docs) - 10} more")
    print()

    # ── Query 3: Search for stable iron compounds ─────────────────────────
    print("=" * 60)
    print("Query 3: Stable iron-containing compounds (first 10)")
    print("=" * 60)
    docs = mpr.summary.search(
        elements=["Fe"],
        is_stable=True,
        fields=["material_id", "formula_pretty", "formation_energy_per_atom",
                "band_gap", "is_metal"],
        num_chunks=1,
        chunk_size=10,
    )
    print(f"  Found {len(docs)} materials:")
    for d in docs[:10]:
        metal_str = "metal" if d.is_metal else f"gap={d.band_gap:.2f} eV"
        print(f"    {d.material_id}  {d.formula_pretty:<12}  "
              f"Ef={d.formation_energy_per_atom:.3f} eV/atom  {metal_str}")
    print()

    # ── Query 4: Oxidation states for a material ──────────────────────────
    print("=" * 60)
    print("Query 4: Oxidation states of Fe2O3 (mp-19770)")
    print("=" * 60)
    ox = mpr.oxidation_states.get_data_by_id("mp-19770")
    if ox and hasattr(ox, 'possible_species'):
        print(f"  Possible species: {ox.possible_species}")
    else:
        print(f"  Oxidation state data: {ox}")
    print()

print("Done.")
