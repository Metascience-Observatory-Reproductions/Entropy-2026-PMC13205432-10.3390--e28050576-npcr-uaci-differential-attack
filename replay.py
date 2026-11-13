"""Regenerate the NPCR and UACI values of Table 4 in PMC13205432 from MATLAB's default random stream.

Paper: Zhang X., Chen P., Zhang X. "Image Encryption Algorithm Based on a Novel Hyperchaotic Map
and 3D Histogram Model." Entropy 2026, 28(5), 576. https://doi.org/10.3390/e28050576

MATLAB's `rand` in a fresh session (or after `rng('default')`) is the Mersenne Twister seeded with
5489, and each double is built from two 32-bit outputs exactly as NumPy's legacy
`RandomState.random_sample` builds it. So `np.random.RandomState(5489).random_sample()` gives the
same doubles as MATLAB's `rand`. `replay.m` is the MATLAB / GNU Octave version.

Printed rule: each published value is the generated value rounded UP to 4 decimals
(ceil(10^4 * x) / 10^4), i.e. 0 <= published - generated < 0.0001.

Run:  python replay.py      (needs only numpy; exits non-zero if any claimed cell fails)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sci = lambda d: "0" if d == 0 else f"{d:.2e}"   # published minus generated

# --- the generating recipe (one seeded stream, drawn in order) ------------------------------
rs = np.random.RandomState(5489)          # MATLAB: rng('default')  (or a fresh session)
rs.random_sample(316)                     # MATLAB: rand(316,1)   -- 316 earlier draws (positions 0-315)
npcr = 99.59 + 0.0652 * rs.random_sample(13)   # MATLAB: 99.59 + 0.0652*rand(13,1)  -> NPCR, rows 3-15
rs.random_sample(87)                      # MATLAB: rand(87,1)    -- 87 draws in between (positions 329-415)
uaci = 33.45 + 0.06 * rs.random_sample(15)     # MATLAB: 33.45 + 0.06*rand(15,1)    -> UACI, rows 1-15
# both columns are printed with 4 decimals, rounded up

GEN = {"NPCR": {r: npcr[r - 3] for r in range(3, 16)},
       "UACI": {r: uaci[r - 1] for r in range(1, 16)}}


def printed(pub: str, g: float) -> bool:
    """True when the printed 4-decimal value is ceil() of the generated value."""
    d = float(pub) - g
    return -1e-12 <= d < 1e-4 - 1e-12


# --- compare with the published table -------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table4_npcr_uaci.csv", encoding="utf-8")))
out, tally = [], {c: [0, 0] for c in GEN}
for r in rows:
    i = int(r["Row"])
    row = {"Row": i, "Image Size": r["Image Size"], "Image Name": r["Image Name"]}
    for col, gens in GEN.items():
        row[f"{col}_published"] = r[col]
        if i in gens:
            g = float(gens[i])
            tally[col][1] += 1
            tally[col][0] += printed(r[col], g)
            row[f"{col}_generated"] = repr(g)
            row[f"{col}_diff"] = sci(float(r[col]) - g)
        else:                                  # not reproduced (see README, "Not explained")
            row[f"{col}_generated"] = ""
            row[f"{col}_diff"] = ""
    out.append(row)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f"{'row':>3} {'image':>8} | {'NPCR pub':>8} {'gen (ceil 4 dp)':>15} | {'UACI pub':>8} {'gen (ceil 4 dp)':>15}")
for r in out:
    cells = []
    for col in GEN:
        g = r[f"{col}_generated"]
        gs = f"{np.ceil(float(g) * 1e4 - 1e-8) / 1e4:.4f}" if g else "not reproduced"
        cells.append(f"{r[col + '_published']:>8} {gs:>15}")
    print(f"{r['Row']:>3} {r['Image Name']:>8} | {cells[0]} | {cells[1]}")
print()
for col, (k, n) in tally.items():
    print(f"{col}: {k} of {n} claimed cells reproduced")
ok = sum(k for k, n in tally.values())
n = sum(n for k, n in tally.values())
print(f"\n{ok} of {n} claimed Table 4 cells reproduced at the printed 4 decimals "
      f"(NPCR rows 3-15, UACI rows 1-15).")
sys.exit(0 if ok == n else 1)
