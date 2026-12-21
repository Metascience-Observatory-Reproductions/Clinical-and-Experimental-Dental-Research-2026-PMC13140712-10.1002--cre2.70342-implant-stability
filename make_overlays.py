"""Compare Figures 6, 7 and 8 of the article with the supplement and the seed-42 stream.

Needs the article PDF at sources/10.1002--cre2.70342.pdf (PMC Open Access, CC BY 4.0) and
compare.csv from replay.py. The three figures are raster images. Each axis is calibrated from two
labelled ticks of the figure itself (constants below, in pixels of the embedded image); nothing is
fitted to the data. Writes overlays/figure_6_overlay.png, figure_7_overlay.png,
figure_8_overlay.png and figure_comparison.csv.

    Figure 6: histograms of Traditional_ISQ and Deep_Learning_ISQ. The bar heights are read off
              the image at each bin centre and compared with 15-bin histograms recomputed from the
              supplement.
    Figure 7: "Initial Noise Level" (blue x) and "Noise After Reduction" (green x) for implants
              1-100, compared with 100 * u (NumPy seed 42, draws 0-99) and 0.15 times that.
    Figure 8: "Actual Resonance Frequency" (blue dots), compared with 1000 + 4000 * u (NumPy seed
              42, draws 269-368).
"""
import csv
from pathlib import Path

import fitz  # pymupdf
import matplotlib
import numpy as np
from scipy import ndimage

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1002--cre2.70342.pdf"
OUT = HERE / "overlays"
ZOOM = 6  # rendered pixels per PDF point

# --- figure images and their tick calibration (pixels of the embedded 3600-px-wide image) -------
# Figure 6, page 10, image xref 45.  x: grid lines at the tick labels "50" and "70";
# y: grid lines at the tick labels "2" and "16".
F6 = dict(page=9, xref=45, x_ticks=((50, 200.1), (70, 2825.9)), y_ticks=((2, 1593.0), (16, 190.9)))
# Figure 7, page 11, image xref 50.  x: tick marks "0" and "100"; y: tick marks "0" and "100".
F7 = dict(page=10, xref=50, x_ticks=((0, 338.2), (100, 3414.8)), y_ticks=((0, 1693.0), (100, 162.1)))
# Figure 8, page 11, image xref 49.  x: tick marks "0" and "100"; y: tick marks "1000" and "5000".
F8 = dict(page=10, xref=49, x_ticks=((0, 393.0), (100, 3428.9)), y_ticks=((1000, 1686.0), (5000, 319.1)))


def axis(ticks):
    """value -> pixel and pixel -> value from two labelled ticks."""
    (v0, p0), (v1, p1) = ticks
    s = (p1 - p0) / (v1 - v0)
    return (lambda v: p0 + (np.asarray(v, float) - v0) * s), (lambda p: v0 + (np.asarray(p, float) - p0) / s)


def load(fig):
    doc = fitz.open(PDF)
    page = doc[fig["page"]]
    info = [i for i in page.get_image_info(xrefs=True) if i["xref"] == fig["xref"]][0]
    pix = fitz.Pixmap(doc, fig["xref"])
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(int)
    bbox = fitz.Rect(info["bbox"])
    render = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=bbox)
    shown = np.frombuffer(render.samples, np.uint8).reshape(render.height, render.width, render.n)[..., :3]
    scale = render.width / pix.width   # embedded-image pixel -> rendered pixel
    return img, shown, scale


def two_panels(shown, title):
    h, w = shown.shape[:2]
    fig, axs = plt.subplots(1, 2, figsize=(2 * w / 150, h / 150 + 0.6), dpi=150)
    for a in axs:
        a.imshow(shown)
        a.set_xticks([])
        a.set_yticks([])
    axs[0].set_title("as published", fontsize=11)
    fig.suptitle(title, fontsize=13)
    return fig, axs


def finish(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=95)
    plt.close(fig)


# --- the values ------------------------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
trad_pub = np.array([float(r["Traditional_ISQ_published"]) for r in rows])
trad_gen = np.array([float(r["Traditional_ISQ_generated"]) for r in rows])
dl_pub = np.array([float(r["Deep_Learning_ISQ_published"]) for r in rows])
u = np.random.RandomState(42).random_sample(369)
noise_initial = 100 * u[0:100]            # Figure 7 blue
noise_after = 0.15 * noise_initial        # Figure 7 green
freq_actual = 1000 + 4000 * u[269:369]    # Figure 8 blue
comparison = []

# --- Figure 6 ---------------------------------------------------------------------------------
img, shown, sc = load(F6)
X, Xinv = axis(F6["x_ticks"])
Y, Yinv = axis(F6["y_ticks"])
# bar colours of the figure: Traditional only, Deep Learning only, both overlapping
COL = {"trad": (252, 197, 77), "dl": (240, 152, 100), "both": (248, 130, 42), "white": (255, 255, 255)}
names = list(COL)
ref = np.array([COL[k] for k in names])
cls = np.argmin(((img[:, :, None, :] - ref[None, None]) ** 2).sum(-1), axis=2)


def bar_top(x_value, series):
    """Height (counts) of the series' bar at x_value: the highest row whose class is the series'
    own colour or the overlap colour, taken in a 9-pixel-wide column."""
    x = int(round(float(X(x_value))))
    keep = [names.index(series), names.index("both")]
    col = np.isin(cls[:, x - 4:x + 5], keep).mean(1) > 0.5
    top = int(Y(0)) - 3                     # start just above the x axis and climb while the
    while top > int(Y(17)) and col[top - 6:top].any():   # bar continues (gaps under 6 px: grid lines)
        top -= 1
    bar = np.where(col[top:int(Y(0))])[0]
    if not len(bar):                        # no bar of this series here
        return 0.0
    return float(Yinv(top + bar[0] - 0.5))


fig, axs = two_panels(shown, "")
ax = axs[1]
results6 = {}
for label, values, colour, ls in [
        ("Traditional_ISQ, supplement as published (implant 1 = 46.36)", trad_pub, "tab:blue", "-"),
        ("Traditional_ISQ, implant 1 = generator value 60.05", trad_gen, "black", "--"),
        ("Deep_Learning_ISQ, supplement (all 100 reproduced)", dl_pub, "red", "-")]:
    counts, edges = np.histogram(values, bins=15)
    series = "dl" if "Deep" in label else "trad"
    centres = (edges[:-1] + edges[1:]) / 2
    read = np.array([bar_top(c, series) if 50 < c < 75 else np.nan for c in centres])
    agree = int(np.sum(np.abs(read - counts) <= 0.4))
    results6[label] = (agree, len(counts), counts, np.round(read, 1))
    xs = np.repeat(edges, 2)[1:-1]
    ys = np.repeat(counts, 2)
    xs = np.r_[edges[0], xs, edges[-1]]
    ys = np.r_[0, ys, 0]
    ax.plot(X(xs) * sc, Y(ys) * sc, color=colour, ls=ls, lw=1.6, label=f"{label}: {agree} of {len(counts)} bars")
    comparison.append({"figure": "6", "series": label, "plotted": "15 bars",
                       "file_values": len(values), "agree": agree, "of": len(counts),
                       "tolerance": "bar height read to +-0.4 count",
                       "note": "15-bin histogram recomputed from the values"})
ax.legend(loc="upper left", fontsize=9, framealpha=0.9)
ax.set_title("15-bin histograms recomputed from Supplementary Table 1", fontsize=11)
n_trad = sum(results6[list(results6)[1]][2]); n_dl = sum(results6[list(results6)[2]][2])
fig.suptitle(f"Fig. 6: Deep_Learning_ISQ {results6[list(results6)[2]][0]} of 15 bars equal the supplement's histogram; "
             f"Traditional_ISQ {results6[list(results6)[1]][0]} of 15 with implant 1 = 60.05, "
             f"{results6[list(results6)[0]][0]} of 15 with the published 46.36", fontsize=11)
finish(fig, "figure_6_overlay.png")

# --- Figure 7 ---------------------------------------------------------------------------------
img, shown, sc = load(F7)
X, Xinv = axis(F7["x_ticks"])
Y, Yinv = axis(F7["y_ticks"])
R, G, B = img[..., 0], img[..., 1], img[..., 2]
masks = {"blue": (B > 120) & (R < 90) & (G < 90), "green": (G > 90) & (R < 90) & (B < 90) & (G - R > 40)}


def read_markers(mask, expected):
    """For implant i, the centroid row of each run of marker pixels in a 15-pixel column at x = i;
    the run nearest the expected value is the reading."""
    out = np.full(100, np.nan)
    for i in range(1, 101):
        cx = int(round(float(X(i))))
        sl = mask[int(Y(105)):int(Y(-3)), cx - 7:cx + 8].any(1)
        lab, n = ndimage.label(sl)
        runs = [np.where(lab == k)[0].mean() + int(Y(105)) for k in range(1, n + 1) if (lab == k).sum() >= 8]
        if runs:
            vals = Yinv(np.array(runs))
            out[i - 1] = vals[np.argmin(np.abs(vals - expected[i - 1]))]
    return out


fig, axs = two_panels(shown, "")
ax = axs[1]
ids = np.arange(1, 101)
for name, series, gen, tol in [("Initial Noise Level", "blue", noise_initial, 0.5),
                               ("Noise After Reduction", "green", noise_after, 0.5)]:
    read = read_markers(masks[series], gen)
    diff = read - gen
    agree = int(np.sum(np.abs(diff) <= tol))
    located = int(np.sum(~np.isnan(read)))
    comparison.append({"figure": "7", "series": name, "plotted": f"{located} markers located",
                       "file_values": 100, "agree": agree, "of": 100,
                       "tolerance": f"+-{tol} noise units",
                       "note": ("100*u, seed 42 draws 0-99" if series == "blue" else "0.15 * (100*u)")
                       + f"; median reading - value {np.nanmedian(diff):+.2f}, max |diff| {np.nanmax(np.abs(diff)):.2f}"})
    print(f"Figure 7 {name}: not within tolerance or not located: {[int(i) for i in ids[~(np.abs(diff) <= tol)]]}")
    print(f"Figure 7 {name}: {agree} of 100 within +-{tol}; median diff {np.nanmedian(diff):+.3f}; "
          f"max |diff| {np.nanmax(np.abs(diff)):.3f}; ratio green/blue reading median "
          f"{np.nanmedian(read / noise_initial) if series == 'green' else float('nan'):.4f}")
ax.plot(X(ids) * sc, Y(noise_initial) * sc, "+", color="black", ms=7, mew=1.2,
        label="100 × u, NumPy seed 42, draws 0-99")
ax.plot(X(ids) * sc, Y(noise_after) * sc, "+", color="magenta", ms=7, mew=1.2,
        label="0.15 × (100 × u), same draws")
ax.legend(loc="upper left", fontsize=8, framealpha=0.9)
ax.set_title("with the generated values drawn on top", fontsize=11)
a7 = [c for c in comparison if c["figure"] == "7"]
fig.suptitle(f"Fig. 7: {a7[0]['agree']} of 100 blue markers equal 100 × u (seed 42, draws 0-99) and "
             f"{a7[1]['agree']} of 100 green markers equal 0.15 × that (±0.5)", fontsize=12)
finish(fig, "figure_7_overlay.png")

# --- Figure 8 ---------------------------------------------------------------------------------
img, shown, sc = load(F8)
X, Xinv = axis(F8["x_ticks"])
Y, Yinv = axis(F8["y_ticks"])
R, G, B = img[..., 0], img[..., 1], img[..., 2]
dot = (G < 80) & (R < 140) & (B > 50)   # the dark blue dots (the red dashed line may cross them)
yy, xx = np.mgrid[-7:8, -7:8]
disc = (xx ** 2 + yy ** 2) <= 49


def covered(px, py):
    return dot[int(round(py)) - 7:int(round(py)) + 8, int(round(px)) - 7:int(round(px)) + 8][disc].mean()


cov = np.array([covered(X(i), Y(f)) for i, f in zip(ids, freq_actual)])
SHIFT = 150  # Hz, control: the same disc 150 Hz above and below the generated value
ctrl = np.array([max(covered(X(i), Y(f + SHIFT)), covered(X(i), Y(f - SHIFT))) for i, f in zip(ids, freq_actual)])
agree = int(np.sum(cov >= 0.8))
print("Figure 8 dots below 80% cover:", [(int(i), round(float(c), 2)) for i, c in zip(ids, cov) if c < 0.8])
ctrl_hits = int(np.sum(ctrl >= 0.8))
px_per_hz = abs(float(Y(1001)) - float(Y(1000)))
comparison.append({"figure": "8", "series": "Actual Resonance Frequency", "plotted": "100 dots",
                   "file_values": 100, "agree": agree, "of": 100,
                   "tolerance": f"dot pixels cover >=80% of a 7-px-radius disc (+-{7 / px_per_hz:.0f} Hz) at the value",
                   "note": f"1000+4000*u, seed 42 draws 269-368; control 150 Hz away: {ctrl_hits} of 100"})
print(f"Figure 8: {agree} of 100 dots at 1000 + 4000*u (draws 269-368); control +-{SHIFT} Hz: {ctrl_hits} of 100")
fig, axs = two_panels(shown, "")
ax = axs[1]
ax.plot(X(ids) * sc, Y(freq_actual) * sc, "+", color="lime", ms=8, mew=1.6,
        label="1000 + 4000 × u, NumPy seed 42, draws 269-368")
ax.legend(loc="upper left", fontsize=8, framealpha=0.9)
ax.set_title("with the generated values drawn on top", fontsize=11)
fig.suptitle(f"Fig. 8: {agree} of 100 'Actual Resonance Frequency' dots sit on 1000 + 4000 × u "
             f"(seed 42, draws 269-368)", fontsize=12)
finish(fig, "figure_8_overlay.png")

# --- table ------------------------------------------------------------------------------------
with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(comparison[0]))
    w.writeheader()
    w.writerows(comparison)
for label, (agree, n, counts, read) in results6.items():
    print(f"Figure 6 {label}: {agree} of {n} bars; histogram {counts.tolist()}; read {read.tolist()}")
print("wrote overlays/ and figure_comparison.csv")
