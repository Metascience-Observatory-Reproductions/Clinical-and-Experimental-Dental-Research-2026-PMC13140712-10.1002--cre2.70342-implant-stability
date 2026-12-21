"""Rebuild supplementary_table_1.csv from the supplementary PDF (needs pymupdf).

    python transcribe_supplement.py sources/CRE2-12-e70342-s001.pdf supplementary_table_1.csv

The PDF's text layer lists each table cell on its own line, six cells per implant, with the
column header repeated on every page. This drops the caption and headers and keeps every row.
"""
import csv
import sys

import fitz  # pymupdf

src, out = sys.argv[1], sys.argv[2]
lines = []
for page in fitz.open(src):
    lines += [s.strip() for s in page.get_text().split("\n") if s.strip()]

HEADER_LINES = {"Implant_ID Bone_DensityInsertion_Torque", "(Ncm)",
                "Traditional_ISQDeep_Learning_ISQ Noise_Level"}
body = [s for s in lines if s not in HEADER_LINES
        and not s.startswith("Supplementary Table") and not s.startswith("Measurements Across")]
rows = [body[k:k + 6] for k in range(0, len(body), 6)]
assert len(rows) == 100 and all(int(r[0]) == i + 1 for i, r in enumerate(rows))

with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Implant_ID", "Bone_Density", "Insertion_Torque (Ncm)", "Traditional_ISQ",
                "Deep_Learning_ISQ", "Noise_Level"])
    w.writerows(rows)
print(f"{len(rows)} rows written to {out}")
