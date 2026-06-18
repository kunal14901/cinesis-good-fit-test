"""
Cinesis Good Fit Test — Solution
Part A: Extract driver profile from conversation transcript
Part B: Rank eligible loads by effective rate/mile
"""

import math
import openpyxl

# ── Haversine distance (miles) ────────────────────────────────────────────────

def haversine(lat1, lon1, lat2, lon2):
    R = 3958.8  # Earth radius in miles
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi   = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


# ── Part A — Driver Profile (extracted from "Sample Conversation" tab) ───────
#
# Evidence from transcript:
#   Current location : "I'm in Dallas"                 → Dallas, TX
#   Home base        : Dispatch: "You're based in San Antonio?"
#                      Driver:   "Yes, that's correct."  → San Antonio, TX
#   Min rate/mile    : "As long as it's above $2 per mile, I'll consider it."
#   Equipment        : "I run a hotshot gooseneck trailer."
#   Weight capacity  : Never stated explicitly; hotshot gooseneck typical max
#                      is ≈ 20,000 lb — used as implied capacity.

DRIVER = {
    "current_location": "Dallas, TX",
    "current_lat":       32.7767,
    "current_lon":      -96.7970,
    "home_base":        "San Antonio, TX",
    "home_lat":          29.4241,
    "home_lon":         -98.4936,
    "min_rate_per_mile": 2.00,
    "equipment":        ["Hotshot", "Gooseneck"],
    "weight_capacity_lb": 20_000,
}

print("=" * 60)
print("PART A — Extracted Driver Profile")
print("=" * 60)
for k, v in DRIVER.items():
    print(f"  {k:<22}: {v}")


# ── Part B — Load Ranking ─────────────────────────────────────────────────────

LOADS = [
    {"id": "L01", "origin": "Fort Worth",  "olat":  32.7555, "olon": -97.3308,
     "dest": "Oklahoma City", "dlat": 35.4676, "dlon": -97.5164,
     "trailer": "Van",      "weight": 42000, "price": 620},
    {"id": "L02", "origin": "Houston",     "olat":  29.7604, "olon": -95.3698,
     "dest": "Laredo",       "dlat": 27.5306, "dlon": -99.4803,
     "trailer": "Hotshot",  "weight": 11500, "price": 1600},
    {"id": "L03", "origin": "Austin",      "olat":  30.2672, "olon": -97.7431,
     "dest": "Corpus Christi","dlat": 27.8006, "dlon": -97.3964,
     "trailer": "Gooseneck","weight": 14200, "price": 1500},
    {"id": "L04", "origin": "Plano",       "olat":  33.0198, "olon": -96.6989,
     "dest": "Memphis",      "dlat": 35.1495, "dlon": -90.0490,
     "trailer": "Van",      "weight": 38000, "price": 1500},
    {"id": "L05", "origin": "Waco",        "olat":  31.5493, "olon": -97.1467,
     "dest": "San Antonio",  "dlat": 29.4241, "dlon": -98.4936,
     "trailer": "Flatbed",  "weight":  9800, "price": 640},
    {"id": "L06", "origin": "Shreveport",  "olat":  32.5252, "olon": -93.7502,
     "dest": "Atlanta",      "dlat": 33.7490, "dlon": -84.3880,
     "trailer": "Van",      "weight": 46500, "price": None},   # MISSING price
    {"id": "L07", "origin": "Tulsa",       "olat":  36.1540, "olon": -95.9928,
     "dest": None,           "dlat": None,    "dlon": None,
     "trailer": "Hotshot",  "weight": 13400, "price": 1100},   # MISSING dest
    {"id": "L08", "origin": "Dallas",      "olat":  32.7767, "olon": -96.7970,
     "dest": "McAllen",      "dlat": 26.2034, "dlon": -98.2300,
     "trailer": "Hotshot",  "weight": 12600, "price": 1700},
]

# ── Filtering rules ───────────────────────────────────────────────────────────
# 1. Trailer type must be in driver's equipment list
# 2. Load weight must be ≤ driver's weight capacity
# 3. Missing price or destination → skip (cannot compute effective rate)
# 4. After computing effective rate, must be ≥ driver's minimum rate/mile

ELIGIBLE = []
SKIPPED  = []

print("\n" + "=" * 60)
print("PART B — Load Filtering & Ranking")
print("=" * 60)

for load in LOADS:
    lid = load["id"]

    # Hard data-quality filters
    if load["price"] is None:
        SKIPPED.append((lid, "missing price — cannot compute rate"))
        continue
    if load["dlat"] is None:
        SKIPPED.append((lid, "missing destination — cannot compute distance"))
        continue

    # Equipment filter
    if load["trailer"] not in DRIVER["equipment"]:
        SKIPPED.append((lid, f"trailer {load['trailer']!r} not in driver equipment"))
        continue

    # Weight filter
    if load["weight"] > DRIVER["weight_capacity_lb"]:
        SKIPPED.append((lid, f"weight {load['weight']:,} lb > capacity {DRIVER['weight_capacity_lb']:,} lb"))
        continue

    # Distance calculations
    dh_to_origin = haversine(DRIVER["current_lat"], DRIVER["current_lon"],
                             load["olat"],          load["olon"])
    loaded_miles = haversine(load["olat"], load["olon"],
                             load["dlat"], load["dlon"])
    dh_home      = haversine(load["dlat"],      load["dlon"],
                             DRIVER["home_lat"], DRIVER["home_lon"])

    total_miles      = dh_to_origin + loaded_miles + dh_home
    effective_rate   = load["price"] / total_miles

    # Rate filter
    if effective_rate < DRIVER["min_rate_per_mile"]:
        SKIPPED.append((lid, f"effective rate ${effective_rate:.3f}/mi < min ${DRIVER['min_rate_per_mile']:.2f}/mi"))
        continue

    ELIGIBLE.append({
        "id":             lid,
        "origin":         load["origin"],
        "dest":           load["dest"],
        "price":          load["price"],
        "dh_to_origin":   dh_to_origin,
        "loaded_miles":   loaded_miles,
        "dh_home":        dh_home,
        "total_miles":    total_miles,
        "effective_rate": effective_rate,
    })

# Rank eligible loads by effective rate descending
ELIGIBLE.sort(key=lambda x: x["effective_rate"], reverse=True)

print("\nSkipped loads:")
for lid, reason in SKIPPED:
    print(f"  {lid}: {reason}")

print("\nEligible loads ranked by effective rate/mile:")
print(f"  {'Rank':<5} {'ID':<5} {'Route':<35} {'Price':>8} {'TotalMi':>9} {'Rate/Mi':>9}")
print("  " + "-" * 75)
for rank, load in enumerate(ELIGIBLE, 1):
    route = f"{load['origin']} -> {load['dest']}"
    print(f"  {rank:<5} {load['id']:<5} {route:<35} ${load['price']:>7,.0f} "
          f"{load['total_miles']:>9.1f} ${load['effective_rate']:>8.3f}")

TOP3 = ELIGIBLE[:3]

print(f"\nTOP 3 LOADS:")
for rank, load in enumerate(TOP3, 1):
    print(f"  #{rank}  {load['id']}  effective rate = ${load['effective_rate']:.3f}/mile")


# ── Write answers back into the Excel file ───────────────────────────────────

wb = openpyxl.load_workbook("cinesis_good_fit_test_clean.xlsx")

# --- Part A tab ---
ws_a = wb["Part A (Fill In)"]
answers_a = {
    "Current Location":     DRIVER["current_location"],
    "Current Lat":          DRIVER["current_lat"],
    "Current Lon":          DRIVER["current_lon"],
    "Home Base":            DRIVER["home_base"],
    "Home Lat":             DRIVER["home_lat"],
    "Home Lon":             DRIVER["home_lon"],
    "Minimum Rate Per Mile": f"${DRIVER['min_rate_per_mile']:.2f}",
    "Equipment Type(s)":    " / ".join(DRIVER["equipment"]),
    "Weight Capacity (lb)": f"~{DRIVER['weight_capacity_lb']:,} (implied)",
}

for row in ws_a.iter_rows():
    field_cell = row[0]
    answer_cell = row[1]
    if field_cell.value in answers_a:
        answer_cell.value = answers_a[field_cell.value]

# --- Part B tab ---
ws_b = wb["Part B (Fill In)"]
rank_row = None
for row in ws_b.iter_rows():
    if row[0].value == 1.0:
        rank_row = row[0].row
        break

if rank_row:
    for i, load in enumerate(TOP3):
        ws_b.cell(row=rank_row + i, column=2).value = load["id"]
        ws_b.cell(row=rank_row + i, column=3).value = round(load["effective_rate"], 3)

wb.save("cinesis_good_fit_test_clean.xlsx")
print("\nExcel file updated successfully.")
