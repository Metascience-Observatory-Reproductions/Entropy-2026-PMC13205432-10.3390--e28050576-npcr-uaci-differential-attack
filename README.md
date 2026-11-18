# Reproducing data in "Image Encryption Algorithm Based on a Novel Hyperchaotic Map and 3D Histogram Model" with a random number generator

**Summary**

- 28 of the 30 NPCR and UACI values in Table 4 (all 15 UACI cells, and NPCR for rows 3–15) equal
  draws from MATLAB's default random stream (Mersenne Twister, seed 5489) at the printed 4 decimals.
- Recipe: NPCR = `99.59 + 0.0652*rand`, UACI = `33.45 + 0.06*rand`, each rounded up to 4 decimals,
  drawn from one stream: 316 draws, 13 NPCR values, 87 draws, 15 UACI values.
- The paper presents Table 4 as the measured results of a differential-attack test on 15 test images,
  computed with MATLAB R2018a. It does not say any of the values were simulated or drawn at random.
- NPCR is a count of changed pixels divided by the pixel count. For six reproduced cells (three
  256 × 256 images, three 512 × 512 images) no whole number of changed pixels gives the printed value.
  The two NPCR cells that do not reproduce (rows 1–2) are both whole pixel counts.

## Paper

Xiaoqiang Zhang, Pengfei Chen, Xueheng Zhang. "Image Encryption Algorithm Based on a Novel
Hyperchaotic Map and 3D Histogram Model." *Entropy* 2026, 28(5), 576.
DOI [10.3390/e28050576](https://doi.org/10.3390/e28050576);
Europe PMC [PMC13205432](https://europepmc.org/article/PMC/PMC13205432).

## Table

Table 4 is captioned "Analysis of differential attack (PSNR and UACI)." Its columns are Image Size,
Image Name, NPCR and UACI, with five 256 × 256 images (5.1.09–5.1.13), six 512 × 512 images (Baboon,
Boat, House, Peppers, Tank, Ruler) and four 1024 × 1024 images (1.3.03, 1.4.03, 1.4.05, 3.2.25).
The caption names PSNR, but the column is headed NPCR.

What the paper says about the values:

- Section 5.1.3 (Differential Attack Analysis) defines NPCR and UACI from two ciphertext images
  (equations 22–24) and says: "In this test, randomly chosen pixels in the plain image are altered at
  arbitrary positions. Because different image sizes may affect the test outcomes [43], we conducted
  experiments on multiple images of various sizes, with the results listed in Table 4."
- The same section: "The obtained NPCR and UACI figures approximate the theoretical ideals well."
  The stated ideals are "99.6094% and 33.4635%".
- Section 4 (Simulation Experiments): "a series of simulations were conducted using MATLAB R2018a"
  and "Test images were sourced from the USC-SIPI image archive". Here "simulations" means running the
  encryption algorithm on test images.
- Table 5 lists "Proposed (on average)" NPCR and UACI per image size, and the Abstract reports
  average NPCR and UACI "being 99.6137 and 33.4783".
- Data Availability Statement: "The original contributions presented in this study are included in
  the article."

## Finding

The recipe, in MATLAB (the paper's stated software):

```matlab
rng('default')                    % or a fresh MATLAB session: Mersenne Twister, seed 5489
rand(316, 1);                     % 316 earlier draws
npcr = 99.59 + 0.0652*rand(13,1); % NPCR, Table 4 rows 3-15
rand(87, 1);                      % 87 draws in between
uaci = 33.45 + 0.06*rand(15,1);   % UACI, Table 4 rows 1-15
% printed: each value rounded up to 4 decimals, ceil(1e4*x)/1e4
```

- **Ranges.** NPCR is uniform on [99.59, 99.6552) and UACI uniform on [33.45, 33.51). The reproduced
  NPCR cells run from 99.5940 to 99.6443 and the UACI cells from 33.4555 to 33.5026.
- **Rounding.** Every printed value is the generated value rounded up: 0 ≤ published − generated <
  0.0001 for all 28 cells (`compare.csv`).
- **Stream positions.** NPCR rows 3–15 are draws 316–328 and UACI rows 1–15 are draws 416–430 of the
  same stream, in table order. One program seeded once can produce both columns.
- **Derived values.** Table 5's three "Proposed (on average)" rows equal the means of Table 4's rows
  for each image size (6 of 6 values; check 1). The Abstract's 99.6137 and 33.4783 are the 256 × 256
  averages.
- **Disclosure.** The paper does not say that any NPCR or UACI value was simulated or drawn from a
  random-number generator.

`python replay.py` regenerates the two columns with NumPy, whose legacy `RandomState(5489)` gives the
same doubles as MATLAB's default `rand`. It writes `compare.csv` and ends with:

```
28 of 28 claimed Table 4 cells reproduced at the printed 4 decimals (NPCR rows 3-15, UACI rows 1-15).
```

`octave --no-gui --quiet replay.m` runs the MATLAB recipe and ends with
`28 of 28 claimed Table 4 cells reproduced at the printed 4 decimals in MATLAB/Octave.`

## Published vs generated values

Generated values are shown rounded up to 4 decimals, as printed. Exact values are in `compare.csv`.

<table>
<tr><th rowspan="2">Image Size</th><th rowspan="2">Image Name</th><th colspan="2">NPCR</th><th colspan="2">UACI</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>256 × 256</td><td>5.1.09</td><td>99.6094</td><td>not reproduced</td><td>33.4819</td><td>33.4819</td></tr>
<tr><td>256 × 256</td><td>5.1.10</td><td>99.6017</td><td>not reproduced</td><td>33.4696</td><td>33.4696</td></tr>
<tr><td>256 × 256</td><td>5.1.11</td><td>99.6182</td><td>99.6182</td><td>33.4564</td><td>33.4564</td></tr>
<tr><td>256 × 256</td><td>5.1.12</td><td>99.6439</td><td>99.6439</td><td>33.4867</td><td>33.4867</td></tr>
<tr><td>256 × 256</td><td>5.1.13</td><td>99.5955</td><td>99.5955</td><td>33.4968</td><td>33.4968</td></tr>
<tr><td>512 × 512</td><td>Baboon</td><td>99.5987</td><td>99.5987</td><td>33.4755</td><td>33.4755</td></tr>
<tr><td>512 × 512</td><td>Boat</td><td>99.6014</td><td>99.6014</td><td>33.4555</td><td>33.4555</td></tr>
<tr><td>512 × 512</td><td>House</td><td>99.6155</td><td>99.6155</td><td>33.4660</td><td>33.4660</td></tr>
<tr><td>512 × 512</td><td>Peppers</td><td>99.6443</td><td>99.6443</td><td>33.4593</td><td>33.4593</td></tr>
<tr><td>512 × 512</td><td>Tank</td><td>99.6424</td><td>99.6424</td><td>33.4669</td><td>33.4669</td></tr>
<tr><td>512 × 512</td><td>Ruler</td><td>99.5940</td><td>99.5940</td><td>33.4765</td><td>33.4765</td></tr>
<tr><td>1024 × 1024</td><td>1.3.03</td><td>99.6161</td><td>99.6161</td><td>33.4817</td><td>33.4817</td></tr>
<tr><td>1024 × 1024</td><td>1.4.03</td><td>99.6244</td><td>99.6244</td><td>33.4775</td><td>33.4775</td></tr>
<tr><td>1024 × 1024</td><td>1.4.05</td><td>99.6172</td><td>99.6172</td><td>33.5026</td><td>33.5026</td></tr>
<tr><td>1024 × 1024</td><td>3.2.25</td><td>99.6329</td><td>99.6329</td><td>33.4811</td><td>33.4811</td></tr>
</table>

## Supporting observations

`python checks.py` prints these. Checks 1–5 and 7 use no generator.

1. **Table 5 averages.** The six "Proposed (on average)" values in Table 5 equal the means of Table 4
   rows 1–5, 6–11 and 12–15, rounded to 4 decimals (two of the means are exact ties, 99.616050 and
   99.622650, and match with ties to even). The 256 × 256 NPCR average (99.6137) includes the two
   unreproduced rows; rows 3–5 alone average 99.61920.
2. **Whole pixel counts.** By equation 23, NPCR = 100 × (changed pixels) / (m × n), so a 256 × 256
   value moves in steps of 0.0015259 percentage points. Rows 3, 4 and 5 (99.6182, 99.6439, 99.5955)
   match no whole pixel count, rounded or truncated, nor one over three colour channels. Rows 1 and 2,
   which do not reproduce, are exactly 65,280 and 65,275 changed pixels. Among the 512 × 512 images,
   rows 9, 10 and 11 (Peppers 99.6443, Tank 99.6424, Ruler 99.5940) match no whole pixel count. A
   4-decimal value chosen at random matches one with probability about 0.10 at 256 × 256 and 0.39
   at 512 × 512. At 1024 × 1024 every 4-decimal value matches one, so those rows say nothing.
3. **Row 1 NPCR.** 99.6094 is the stated ideal NPCR, and equals 100 × 255/256 = 99.609375 rounded.
4. **Ranges.** The 13 reproduced NPCR cells span 99.5940–99.6443 (mean 99.6188) and the 15 UACI cells
   33.4555–33.5026 (mean 33.4756), inside the recipe ranges.
5. **Table 3.** The key-sensitivity "Pixel Difference Ratio" of Figure 12c (99.5987%) equals Table 4's
   NPCR for Baboon (row 6, reproduced). The other Table 3 values match no Table 4 NPCR cell.
6. **Rows 1–2 in the stream.** The two draws just before the reproduced NPCR block (positions 314–315)
   print as 99.6422 and 99.6196, not 99.6094 and 99.6017. No two consecutive positions in the first
   20,000 draws print as 99.6094 then 99.6017, whether rounded up, rounded or rounded down.
7. **Text against tables.** Section 5.3.1 says the 512 × 512 averages deviate from the ideals by
   "not exceeding 0.003%". Table 5's 512 × 512 averages deviate by +0.0066 (NPCR) and +0.0031 (UACI)
   percentage points, and 11 of the 12 512 × 512 cells in Table 4 deviate by more than 0.003.

A screen of all 33 numeric columns in the paper's tables (`screen/`, run with
`rngdetect screen --gpu --deep`) found only the two Table 4 columns.

## Not explained

- **NPCR rows 1–2** (5.1.09: 99.6094; 5.1.10: 99.6017). They are not the two draws before the
  reproduced block. The screen matched the NPCR column only from row 3, and two values are too few to
  test against other streams on their own. Both are whole pixel counts for a 256 × 256 image, and row 1 equals the stated ideal
  value. They may come from a computation on the images, or have been entered separately.
- **Stream positions 0–315 and 329–415.** 316 draws come before the NPCR block and 87 between the
  NPCR and UACI blocks. No other table value was found in them (`screen/`). They may have been used for
  something not printed, such as the two NPCR cells' rows or other quantities.
- **The caption's "PSNR".** The caption says "(PSNR and UACI)" while the column says NPCR.

## Open checks

- Whether the 1024 × 1024 images and the Tank, Ruler and 5.1.x images were run at all: the Section 4
  text describes "Four grayscale images, each with a size of 512 × 512".
- MATLAB's `randi([995901 996552])/1e4` equals `ceil(1e4*(99.59 + 0.0652*rand))/1e4` if `randi`
  takes one `rand` per integer as `ceil(k*rand)`. This was not checked in MATLAB (Octave's `randi`
  over-draws and cannot test it).
- No thesis, preprint or conference version was found by a web search for the title. A Chinese
  thesis by a co-author (China University of Mining and Technology) may exist and was not searched.
- The comparison values in Table 5 (Refs. [34]–[45]) were not checked against the cited papers.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- MATLAB's default generator is `mt19937ar` seeded with 5489; each `rand` double takes two 32-bit
  outputs, `(a>>5, b>>6)`, exactly as NumPy's legacy `random_sample`. Octave has no `rng('default')`,
  so `replay.m` loads the same Mersenne Twister state from `mt19937_seed5489_state.txt` (624 state
  words and a position word); its first two draws are 0.8147 and 0.9058.
- Rounding up to 4 decimals is the same as `99.5901 + 0.0652*u` rounded down, which is how the
  kit below states the NPCR block; both forms reproduce all 13 cells.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 4, column 'UACI' | `np.random.seed(5489)`, then `33.45 + 0.06 * np.random.random_sample(431)` | `rng('default')`, then `33.45 + 0.06 * rand(431, 1)` | 416–430 | 15 of 15 |
| F1B2 | Table 4, column 'NPCR' | `np.random.seed(5489)`, then `99.5901 + 0.0652 * np.random.random_sample(329)` | `rng('default')`, then `99.5901 + 0.0652 * rand(329, 1)` | 316–328 | 13 of 13 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table4_npcr_uaci.csv` | Table 4 as published, all 15 rows |
| `table5_npcr_uaci_comparison.csv` | Table 5 as published |
| `table3_key_sensitivity.csv` | Table 3 as published |
| `replay.py` | regenerates NPCR and UACI with NumPy, writes `compare.csv`, exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | consistency checks (averages, pixel counts, text claims, rows 1–2) |
| `compare.csv` | published, generated and difference for every Table 4 cell |
| `screen/` | the table columns screened with `rngdetect` and its output |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research received no external funding."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
