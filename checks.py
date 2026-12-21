"""Consistency checks on Supplementary Table 1 that need no generator.

Prints numbered observations. Reads supplementary_table_1.csv, figure_comparison.csv (written by
make_overlays.py) and, if present, rngdetect_replay_kit/published_values.csv.
"""
import csv
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "supplementary_table_1.csv", encoding="utf-8")))
torque = np.array([float(r["Insertion_Torque (Ncm)"]) for r in rows])
trad = np.array([float(r["Traditional_ISQ"]) for r in rows])
dl = np.array([float(r["Deep_Learning_ISQ"]) for r in rows])
bone = Counter(r["Bone_Density"] for r in rows)
noise = Counter(r["Noise_Level"] for r in rows)
n = 0


def obs(text):
    global n
    n += 1
    print(f"{n}. {text}")


obs(f"Rows: {len(rows)} implants, Implant_ID 1-{len(rows)}, one row per implant (the Methods describe "
    f"three acquisitions per implant, 300 signal samples). No column holds a reference ISQ, a predicted ISQ, "
    f"an SNR or the training/validation/test assignment, so Tables 2 and 3 cannot be recomputed.")

obs(f"Insertion torque: supplement mean ± SD {torque.mean():.2f} ± {torque.std(ddof=1):.2f} Ncm, "
    f"range {torque.min():.2f}-{torque.max():.2f}; Table 1 prints \"35.2 ± 10.4\" and range \"15–60\". "
    f"No torque value is below 20 ({int(np.sum(torque < 20))} values < 20); the range of uniform(20, 60) is 20-60.")

obs(f"Bone density: supplement Low/Medium/High = {bone['Low']}/{bone['Medium']}/{bone['High']}; "
    f"Table 1 prints \"33/34/33\". The supplement has 3 categories; the Methods encode "
    f"\"Type I–IV per the Lekholm and Zarb classification\" as a four-dimensional one-hot vector.")

obs(f"Noise_Level (categorical): Low/Medium/High = {noise['Low']}/{noise['Medium']}/{noise['High']}. "
    f"Figure 7 plots numeric noise levels (0-100) per implant; the paper does not define the categories.")

others = trad[1:]
obs(f"Implant 1 Traditional_ISQ is {trad[0]:.2f}; the other 99 values range {others.min():.2f}-{others.max():.2f} "
    f"(mean {others.mean():.2f}, SD {others.std(ddof=1):.2f}), so 46.36 lies "
    f"{(others.mean() - trad[0]) / others.std(ddof=1):.1f} SD below their mean and is the column's only value below 50.")

obs(f"Column summaries against the generator's parameters: Traditional_ISQ {trad.mean():.2f} ± {trad.std(ddof=1):.2f} "
    f"(implants 2-100: {others.mean():.2f} ± {others.std(ddof=1):.2f}; normal(60, 5)), Deep_Learning_ISQ "
    f"{dl.mean():.2f} ± {dl.std(ddof=1):.2f} (normal(65, 4)). Deep_Learning_ISQ minus Traditional_ISQ: "
    f"mean {np.mean(dl - trad):.2f}, correlation between the two columns r = {np.corrcoef(trad, dl)[0, 1]:.3f}.")

fc = HERE / "figure_comparison.csv"
if fc.exists():
    for r in csv.DictReader(open(fc, encoding="utf-8")):
        obs(f"Figure {r['figure']}, {r['series']}: {r['agree']} of {r['of']} agree ({r['tolerance']}); {r['note']}.")
else:
    obs("figure_comparison.csv not found: run make_overlays.py (needs sources/10.1002--cre2.70342.pdf).")

kit = HERE / "rngdetect_replay_kit" / "published_values.csv"
if kit.exists():
    kv = [float(r["published"]) for r in csv.DictReader(open(kit, encoding="utf-8"))]
    pool = Counter(f"{v:.2f}" for v in np.r_[torque, trad, dl])
    missing = Counter(f"{v:.2f}" for v in kv) - pool
    obs(f"Transcription check: all {len(kv) - sum(missing.values())} of {len(kv)} values in the screen's replay kit "
        f"occur in this transcription's numeric columns ({sum(missing.values())} do not).")
