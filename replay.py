"""Regenerate Supplementary Table 1 of Cao and Zhao (2026) with NumPy and compare every cell.

One program, seeded once with np.random.seed(42), draws the five generated columns in table
order. NumPy's legacy RandomState stream has not changed between NumPy versions.

Writes compare.csv (published, generated, diff for every cell) and exits non-zero if any cell
counted as reproduced differs from the published value at its printed precision (2 decimals).
Implant 1's Traditional_ISQ does not reproduce; it is reported, not counted (see README).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NOT_CLAIMED = {(1, "Traditional_ISQ")}   # published 46.36, generated 60.05: listed under "Not explained"

# --- the generating program ----------------------------------------------------------------
np.random.seed(42)
bone_density = np.random.choice(["Low", "Medium", "High"], 100)    # Bone_Density
torque = np.random.uniform(20, 60, 100)                             # Insertion_Torque (Ncm)
traditional = np.random.normal(60, 5, 100)                          # Traditional_ISQ
deep_learning = np.random.normal(65, 4, 100)                        # Deep_Learning_ISQ
noise_level = np.random.choice(["Low", "Medium", "High"], 100)     # Noise_Level

GEN = {"Bone_Density": bone_density, "Insertion_Torque (Ncm)": torque,
       "Traditional_ISQ": traditional, "Deep_Learning_ISQ": deep_learning, "Noise_Level": noise_level}
NUMERIC = ["Insertion_Torque (Ncm)", "Traditional_ISQ", "Deep_Learning_ISQ"]
CATEGORICAL = ["Bone_Density", "Noise_Level"]

# --- compare with the transcription --------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "supplementary_table_1.csv", encoding="utf-8")))
assert len(rows) == 100

out = []
tally = {c: [0, 0] for c in NUMERIC + CATEGORICAL}   # reproduced, claimed
bad, not_reproduced = [], []
for i, r in enumerate(rows):
    implant = int(r["Implant_ID"])
    rec = {"Implant_ID": implant}
    for col in NUMERIC + CATEGORICAL:
        pub_text, gen = r[col], GEN[col][i]
        if col in NUMERIC:
            pub, g = float(pub_text), float(gen)
            d = pub - g
            ok = f"{g:.2f}" == pub_text                       # equal at the printed precision
            rec[f"{col}_published"] = pub_text
            rec[f"{col}_generated"] = repr(g)
            rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
        else:
            ok = str(gen) == pub_text
            rec[f"{col}_published"] = pub_text
            rec[f"{col}_generated"] = str(gen)
            rec[f"{col}_diff"] = ""
        if (implant, col) in NOT_CLAIMED:
            not_reproduced.append((implant, col, pub_text, rec[f"{col}_generated"], ok))
            continue
        tally[col][1] += 1
        tally[col][0] += ok
        if not ok:
            bad.append((implant, col, pub_text, rec[f"{col}_generated"]))
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("Supplementary Table 1, 100 implants; np.random.seed(42), columns drawn in table order")
for col in NUMERIC + CATEGORICAL:
    k, n = tally[col]
    print(f"  {col:24s} {k:3d} of {n:3d} cells reproduced")
for implant, col, pub, gen, ok in not_reproduced:
    print(f"  not reproduced (not counted): implant {implant} {col}: published {pub}, generated {float(gen):.2f}")
for b in bad:
    print("  MISMATCH:", b)
num_ok = sum(tally[c][0] for c in NUMERIC); num_n = sum(tally[c][1] for c in NUMERIC)
cat_ok = sum(tally[c][0] for c in CATEGORICAL); cat_n = sum(tally[c][1] for c in CATEGORICAL)
print(f"numeric: {num_ok} of {num_n} cells reproduced; categorical: {cat_ok} of {cat_n} cells reproduced")
print(f"{num_ok + cat_ok} of {num_n + cat_n} claimed cells reproduced.")
sys.exit(0 if not bad else 1)
