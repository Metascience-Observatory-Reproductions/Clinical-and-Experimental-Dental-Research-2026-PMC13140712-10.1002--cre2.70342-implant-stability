# Reproducing data in "Deep Learning–Enhanced Resonance Frequency Analysis for Dental Implant Stability Assessment" with a random number generator

**Summary**
- Supplementary Table 1, the paper's "complete dataset" of 100 implants, is reproduced by one NumPy program seeded with `np.random.seed(42)`. That covers 499 of its 500 data cells: bone density and noise level from `np.random.choice(["Low", "Medium", "High"], 100)`, insertion torque from `uniform(20, 60)`, Traditional_ISQ from `normal(60, 5)` and Deep_Learning_ISQ from `normal(65, 4)`, drawn in table order.
- The one cell that does not reproduce is implant 1's Traditional_ISQ: it is printed as 46.36, and the generator gives 60.05. Figure 6's histogram matches the generated value 60.05 (15 of 15 bars), not the printed 46.36 (4 of 15 bars).
- The paper presents these as clinical measurements: "All measurements were derived exclusively from routine clinical acquisitions; no synthetic data augmentation of patient records was employed."
- Two more figures plot values from the same seed. The "Initial Noise Level" markers in Figure 7 are 100 × the first 100 uniform draws of seed 42, and its "Noise After Reduction" markers are 0.15 × the same values. The "Actual Resonance Frequency" dots in Figure 8 are 1000 + 4000 × draws 269–368.
- The supplement does not match the paper's own Table 1. Torque is 39.10 ± 11.54 Ncm, where Table 1 prints "35.2 ± 10.4". Bone density counts are 33/36/31, where Table 1 prints 33/34/33.

## Paper

Zheng Cao, Bi Zhao. "Deep Learning–Enhanced Resonance Frequency Analysis for Dental Implant Stability Assessment". *Clinical and Experimental Dental Research* 12(2), e70342 (2026). DOI: [10.1002/cre2.70342](https://doi.org/10.1002/cre2.70342). Europe PMC: [PMC13140712](https://europepmc.org/article/PMC/PMC13140712).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article ([doi:10.1002/cre2.70342](https://doi.org/10.1002/cre2.70342), or [PMC13140712](https://pmc.ncbi.nlm.nih.gov/articles/PMC13140712/)). Under "Supporting information", download the supplementary file `CRE2-12-e70342-s001.pdf`. Its three pages hold Supplementary Table 1: 100 rows (Implant_ID 1–100) with the columns Bone_Density, Insertion_Torque (Ncm), Traditional_ISQ, Deep_Learning_ISQ and Noise_Level. `supplementary_table_1.csv` in this repository transcribes every row and column. `transcribe_supplement.py` rebuilds it from the PDF.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Clinical-and-Experimental-Dental-Research-2026-PMC13140712-10.1002--cre2.70342-implant-stability.git
   cd Clinical-and-Experimental-Dental-Research-2026-PMC13140712-10.1002--cre2.70342-implant-stability
   ```
3. **Install.** You need Python 3. The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed between NumPy versions.
   ```
   pip install -r requirements.txt
   ```
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Supplementary Table 1, 100 implants; np.random.seed(42), columns drawn in table order
     Insertion_Torque (Ncm)   100 of 100 cells reproduced
     Traditional_ISQ           99 of  99 cells reproduced
     Deep_Learning_ISQ        100 of 100 cells reproduced
     Bone_Density             100 of 100 cells reproduced
     Noise_Level              100 of 100 cells reproduced
     not reproduced (not counted): implant 1 Traditional_ISQ: published 46.36, generated 60.05
   numeric: 299 of 299 cells reproduced; categorical: 200 of 200 cells reproduced
   499 of 499 claimed cells reproduced.
   ```
   Success is the last line `499 of 499 claimed cells reproduced.` with exit status 0. The script also writes `compare.csv`, which gives the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   bone = np.random.choice(['Low', 'Medium', 'High'], 100)
   torque = np.random.uniform(20, 60, 100)
   trad = np.random.normal(60, 5, 100)
   dl = np.random.normal(65, 4, 100)
   for i in range(1, 4):
       print(i + 1, bone[i], round(torque[i], 2), round(trad[i], 2), round(dl[i], 2))
   ```
   It prints:
   ```
   2 Low 20.22 58.17 59.92
   3 High 52.62 63.25 74.56
   4 High 48.27 53.89 72.37
   ```
   These are the rows for implants 2, 3 and 4 of Supplementary Table 1, page 1: `2, Low, 20.22, 58.17, 59.92`; `3, High, 52.62, 63.25, 74.56`; `4, High, 48.27, 53.89, 72.37` (Implant_ID, Bone_Density, Insertion_Torque, Traditional_ISQ, Deep_Learning_ISQ).

## Dataset

Supplementary Table 1 has one row for each of 100 implants. The paper describes it and its source as follows:

- Supporting information: "Supplementary Table 1: Complete dataset of dental implant characteristics and stability measurements across all 100 implants."
- Abstract, Material and Methods: "A retrospective dataset of 100 implants (300 signal samples; three acquisitions per implant) was analyzed."
- Methods, Data Collection and Clinical Acquisition: "All data originated from real clinical acquisitions using a single RFA device (Osstell Beacon, Integration Diagnostics, Gothenburg, Sweden)". The same section says: "All measurements were derived exclusively from routine clinical acquisitions; no synthetic data augmentation of patient records was employed."
- Methods, Performance Evaluation: "The traditional RFA baseline was defined as the direct ISQ value obtained from the Osstell Beacon device output".
- Data Availability Statement: "All data generated or analyzed during the present study are included in this article."

The paper does disclose simulated noise. In Clean Reference Signal Definition and Noise Simulation it says: "Noisy training inputs were generated by superimposing two independently parameterized noise components onto each clean signal". That sentence is about the training waveforms. It does not cover the torque, ISQ or category columns.

## Finding

```python
import numpy as np

np.random.seed(42)                        # one seed for the whole table

# Bone_Density, implants 1-100
bone_density = np.random.choice(["Low", "Medium", "High"], 100)

# Insertion_Torque (Ncm), implants 1-100: uniform between 20 and 60
insertion_torque = np.round(np.random.uniform(20, 60, 100), 2)

# Traditional_ISQ, implants 1-100: normal, mean 60, SD 5
# (implant 1 is printed as 46.36; this gives 60.05)
traditional_isq = np.round(np.random.normal(60, 5, 100), 2)

# Deep_Learning_ISQ, implants 1-100: normal, mean 65, SD 4
deep_learning_isq = np.round(np.random.normal(65, 4, 100), 2)

# Noise_Level, implants 1-100
noise_level = np.random.choice(["Low", "Medium", "High"], 100)

for i in range(100):
    print(i + 1, bone_density[i], f"{insertion_torque[i]:.2f}", f"{traditional_isq[i]:.2f}",
          f"{deep_learning_isq[i]:.2f}", noise_level[i])
```

- **Five columns, one stream.** Each column draws 100 values from the same stream, in the order the columns appear in the table. No column is derived from another.
  - Insertion torque is uniform on 20–60 Ncm. The printed values run from 20.22 to 59.43.
  - Traditional_ISQ is normal(60, 5) and Deep_Learning_ISQ is normal(65, 4).
  - Both category columns are `np.random.choice` over `["Low", "Medium", "High"]` with equal probabilities.
- **Cells reproduced: 499 of 500.** That is 299 of the 300 numeric cells at the printed two decimals, and all 200 category cells. Implant 1's Traditional_ISQ is the exception (see *Not explained*).
- **Stream positions.** In the screen's numbering the torque column is uniform draws 71–170. The two ISQ columns are normal draws 130–229 and 230–329. Every position follows from the single seed and the order of the calls; *Technical notes* explains the counting.
- **No disclosure.** The paper does not say that the torque, ISQ, bone density or noise level values were simulated or generated.

To run and check it, see *How to reproduce*.

## Published vs generated values

Generated values are rounded to the printed two decimals; `*` marks the cell that does not reproduce. All 500 cells are in `compare.csv`.

<table>
<tr><th rowspan="2">Implant_ID</th><th colspan="2">Bone_Density</th><th colspan="2">Insertion_Torque (Ncm)</th><th colspan="2">Traditional_ISQ</th><th colspan="2">Deep_Learning_ISQ</th><th colspan="2">Noise_Level</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>High</td><td>High</td><td>27.95</td><td>27.95</td><td>46.36</td><td>60.05*</td><td>67.20</td><td>67.20</td><td>Low</td><td>Low</td></tr>
<tr><td>2</td><td>Low</td><td>Low</td><td>20.22</td><td>20.22</td><td>58.17</td><td>58.17</td><td>59.92</td><td>59.92</td><td>Medium</td><td>Medium</td></tr>
<tr><td>3</td><td>High</td><td>High</td><td>52.62</td><td>52.62</td><td>63.25</td><td>63.25</td><td>74.56</td><td>74.56</td><td>High</td><td>High</td></tr>
<tr><td>4</td><td>High</td><td>High</td><td>48.27</td><td>48.27</td><td>53.89</td><td>53.89</td><td>72.37</td><td>72.37</td><td>Medium</td><td>Medium</td></tr>
<tr><td>5</td><td>Low</td><td>Low</td><td>49.16</td><td>49.16</td><td>62.68</td><td>62.68</td><td>70.45</td><td>70.45</td><td>Low</td><td>Low</td></tr>
<tr><td colspan="11">implants 6-95: see compare.csv</td></tr>
<tr><td>96</td><td>Low</td><td>Low</td><td>32.83</td><td>32.83</td><td>60.40</td><td>60.40</td><td>72.08</td><td>72.08</td><td>High</td><td>High</td></tr>
<tr><td>97</td><td>Low</td><td>Low</td><td>27.46</td><td>27.46</td><td>55.53</td><td>55.53</td><td>63.76</td><td>63.76</td><td>Medium</td><td>Medium</td></tr>
<tr><td>98</td><td>High</td><td>High</td><td>21.63</td><td>21.63</td><td>58.33</td><td>58.33</td><td>68.22</td><td>68.22</td><td>High</td><td>High</td></tr>
<tr><td>99</td><td>Low</td><td>Low</td><td>43.64</td><td>43.64</td><td>67.80</td><td>67.80</td><td>67.46</td><td>67.46</td><td>Low</td><td>Low</td></tr>
<tr><td>100</td><td>Low</td><td>Low</td><td>47.10</td><td>47.10</td><td>60.64</td><td>60.64</td><td>70.43</td><td>70.43</td><td>Low</td><td>Low</td></tr>
</table>

## Figure 6 compared with the supplementary table, and Figures 7 and 8 compared with the seed-42 stream

All three figures are raster images. `make_overlays.py` calibrates each axis from two of the figure's own labelled ticks and reads the plotted marks off the image. It then compares them with the supplement (Figure 6) or with the seed-42 stream (Figures 7 and 8). The counts come from `figure_comparison.csv`.

| figure | plotted series | compared with | agree | tolerance |
|---|---|---|---|---|
| 6 | Deep Learning ISQ histogram (15 bars) | supplement's Deep_Learning_ISQ, 15 bins | 15 of 15 | bar height ±0.4 count |
| 6 | Traditional ISQ histogram (15 bars) | supplement's Traditional_ISQ as printed (implant 1 = 46.36) | 4 of 15 | bar height ±0.4 count |
| 6 | Traditional ISQ histogram (15 bars) | the same column with implant 1 = 60.05 (generator) | 15 of 15 | bar height ±0.4 count |
| 7 | Initial Noise Level (100 markers) | 100 × u, seed 42, draws 0–99 | 99 of 100 | ±0.5 noise units |
| 7 | Noise After Reduction (100 markers) | 0.15 × (100 × u), same draws | 95 of 100 | ±0.5 noise units |
| 8 | Actual Resonance Frequency (100 dots) | 1000 + 4000 × u, seed 42, draws 269–368 | 99 of 100 | dot covers ≥80% of a ±20 Hz disc |

- **Figure 6** plots the supplement's two ISQ columns as 15-bin histograms of 100 values each, but with implant 1's Traditional_ISQ at 60.05, the generator's value. The printed 46.36 would add a bar at 46.4–48.2, outside the plotted axis (which starts at 50), and would shift every Traditional bin edge. The caption describes the figure as "on the held-out test set", but each histogram contains all 100 implants.
- **Figure 7.** The paper says "Pre‐denoising noise levels (blue markers) exhibited substantial inter‐implant variability, reaching values as high as 100 arbitrary units", and "these noise levels were generated by the controlled parametric simulation model described in Section 2" (Results, Noise Reduction Effectiveness). The blue markers are 100 × `np.random.rand(100)` from seed 42, and the median offset between reading and value is −0.07 units. The green post-denoising markers, described as "consistently reduced to below 20 arbitrary units", sit at 0.15 × the blue values; the median ratio of reading to blue value is 0.148. Implant 73's blue marker could not be separated from its green marker. The reader did not locate the green markers of implants 22, 50, 51, 64 and 73.
- **Figure 8.** The caption reads "Agreement between predicted and reference ISQ values". The plot itself shows "Actual Resonance Frequency" and "Predicted Resonance Frequency" (1,000–5,000) against Implant ID. The actual-frequency dots are 1000 + 4000 × draws 269–368 of seed 42. The one dot below the coverage cut is implant 24, where the red dashed line crosses it; in the overlay its `+` still sits on the dot. As a control, the same disc 150 Hz above or below the value meets the cut for 11 of 100 implants, mostly where it lands on the plotted line.

## Figure overlays

Left: the figure as published. Right: the same figure with the comparison drawn on top. In Figure 6 these are step outlines of the 15-bin histograms recomputed from the supplement: red for Deep_Learning_ISQ (all cells reproduced), blue for Traditional_ISQ as printed, and black dashed for Traditional_ISQ with implant 1 at the generator's value. In Figures 7 and 8 they are `+` marks at the generated values.

![Fig. 6: published, and with the Supplementary Table 1 values drawn on top](overlays/figure_6_overlay.png)

Fig. 6 of Cao et al. 2026 (CC BY 4.0), with the Supplementary Table 1 values drawn on top.

![Fig. 7: published, and with the seed-42 values drawn on top](overlays/figure_7_overlay.png)

Fig. 7 of Cao et al. 2026 (CC BY 4.0), with the seed-42 values drawn on top.

![Fig. 8: published, and with the seed-42 values drawn on top](overlays/figure_8_overlay.png)

Fig. 8 of Cao et al. 2026 (CC BY 4.0), with the seed-42 values drawn on top.

## Supporting observations (`python checks.py`)

1. **The supplement is one row per implant.** The Methods describe three acquisitions per implant (300 signal samples). The table has no reference ISQ, predicted ISQ, SNR or train/validation/test column, so the MAE, RMSE, R² and tolerance accuracy of Tables 2 and 3 cannot be recomputed from it.
2. **Torque disagrees with Table 1.** The supplement gives 39.10 ± 11.54 Ncm, range 20.22–59.43. Table 1 prints "35.2 ± 10.4" and a range of "15–60". No supplement value is below 20, the lower bound of `uniform(20, 60)`.
3. **Bone density disagrees with Table 1 and with the Methods.** The supplement counts Low/Medium/High as 33/36/31, where Table 1 prints "33/34/33". It also has three categories, while the Methods encode "Type I–IV per the Lekholm and Zarb classification" as a four-dimensional one-hot vector.
4. **Noise_Level is undefined.** Its counts are Low/Medium/High 40/32/28. The paper does not define these categories, and Figure 7 plots numeric noise levels.
5. **Implant 1's Traditional_ISQ is the column's only value below 50.** The other 99 values range from 51.06 to 73.67 (mean 60.84, SD 4.56), so 46.36 lies 3.2 SD below their mean.
6. **The columns follow the generator's parameters.** Traditional_ISQ is 60.69 ± 4.76 against normal(60, 5), and Deep_Learning_ISQ is 65.66 ± 4.24 against normal(65, 4). The correlation between the two ISQ columns for the same implant is r = −0.077.
7–12. **Figure comparisons.** These are the six rows of the table above.
13. **Transcription.** After the kit is added, all 299 values in the screen's replay kit occur in this transcription.

## Not explained

- **Implant 1, Traditional_ISQ.** The table prints 46.36, and the stream gives 60.05, a difference of −13.69. No position within the first 5,000 normal draws of seed 42 (either pair alignment), taken as `60 + 5z` or `65 + 4z`, prints as 46.36. As `20 + 40u` it occurs at uniform positions 877, 1459 and 3494, far from this table's draws (`python implant1_search.py`). Figure 6 plots 60.05.
- **Figure 7, green markers.** The factor 0.15 is read from the image (median ratio 0.148). The image cannot tell whether the factor is exact.
- **Figure 8, red dashed line ("Predicted Resonance Frequency").** It was not compared with any generator.
- **Stream gaps.** Figures 7 and 8 use draws 0–99 and 269–368 of a fresh seed-42 stream. Draws 100–268 do not appear in any figure examined.
- **Table 1** (torque and bone density summaries) and **Tables 2–3** (performance metrics) do not follow from the supplement, or cannot be computed from it.

## Open checks

- Whether the authors' raw Osstell Beacon readings, three per implant, exist and agree with the supplement.
- The predicted-frequency line of Figure 8, and whether Figures 7 and 8 come from one program with the supplement.
- No earlier version (thesis, preprint or conference paper) of this work was searched for.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, supplementary PDF table, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

## Technical notes

- `np.random.choice(3 options, 100)` draws masked 32-bit integers and rejects the value 3. For this table it consumes 142 words, which is 71 doubles. So the torque values are uniform doubles 71–170, the screen's blocks F1B1, F2B1 and F3B1.
- The legacy normal generator (polar method) starts after those 171 doubles. In the screen's `numpy_legacy:normal:odd` numbering, which counts from one double after the seed, the ISQ columns are normal draws 130–229 (Traditional) and 230–329 (Deep Learning). The kit's blocks cover 131–329: its F1B3 starts at 131 with implant 2, because implant 1 (draw 130) does not reproduce.
- The Figure 7 and 8 draws are counted from a fresh `np.random.seed(42)`: `np.random.random_sample()` positions 0–99 and 269–368.
- The kit's MATLAB replay (`rng(42); rand`) reproduces the 100 torque values, since MATLAB's `rand` with seed 42 is the same double stream. The paper names Python 3.9 and PyTorch, and the categorical columns use NumPy's `choice`, so the program above is in NumPy.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 1], column  | `np.random.seed(42)`, then `20 + 40 * np.random.random_sample(108)` | `rng(42)`, then `20 + 40 * rand(108, 1)` | 71–107 | 37 of 37 |
| F1B2 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 1], column  | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(65, 4, 267)` | — | 230–266 | 37 of 37 |
| F1B3 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 1], column  | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(60, 5, 167)` | — | 131–166 | 36 of 36 |
| F2B1 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 2], column  | `np.random.seed(42)`, then `20 + 40 * np.random.random_sample(146)` | `rng(42)`, then `20 + 40 * rand(146, 1)` | 108–145 | 38 of 38 |
| F2B2 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 2], column  | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(60, 5, 205)` | — | 167–204 | 38 of 38 |
| F2B3 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 2], column  | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(65, 4, 305)` | — | 267–304 | 38 of 38 |
| F3B1 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 3], column  | `np.random.seed(42)`, then `20 + 40 * np.random.random_sample(171)` | `rng(42)`, then `20 + 40 * rand(171, 1)` | 146–170 | 25 of 25 |
| F3B2 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 3], column  | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(60, 5, 230)` | — | 205–229 | 25 of 25 |
| F3B3 | PMC13140712.1/CRE2-12-e70342-s001.pdf [page 3], column  | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(65, 4, 330)` | — | 305–329 | 25 of 25 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `supplementary_table_1.csv` | Supplementary Table 1, all 100 rows and 6 columns, transcribed |
| `transcribe_supplement.py` | rebuilds the transcription from the supplementary PDF (needs pymupdf) |
| `replay.py` | the NumPy program; compares every cell and writes `compare.csv` |
| `compare.csv` | published, generated and diff for all 500 cells |
| `checks.py` | the numbered observations |
| `implant1_search.py` | searches the seed-42 stream for implant 1's printed 46.36 |
| `make_overlays.py` | reads Figures 6–8 from the article PDF in `sources/` and writes `overlays/` and `figure_comparison.csv` |
| `figure_comparison.csv` | per-series agreement counts for Figures 6–8 |
| `overlays/` | the three overlay images |
| `requirements.txt` | numpy, scipy, pymupdf, matplotlib |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python implant1_search.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "The authors have nothing to report."
