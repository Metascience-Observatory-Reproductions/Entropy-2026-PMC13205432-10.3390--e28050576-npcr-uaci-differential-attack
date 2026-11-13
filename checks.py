"""Consistency checks on Table 4 (NPCR, UACI) of PMC13205432 that need no generator, plus one
search of the seed-5489 stream for the two NPCR cells that replay.py does not reproduce.

Run:  python checks.py      (needs only numpy)
"""

import csv
import math
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
T4 = list(csv.DictReader(open(HERE / "table4_npcr_uaci.csv", encoding="utf-8")))
T5 = list(csv.DictReader(open(HERE / "table5_npcr_uaci_comparison.csv", encoding="utf-8")))
T3 = list(csv.DictReader(open(HERE / "table3_key_sensitivity.csv", encoding="utf-8")))
REPRODUCED_NPCR = set(range(3, 16))          # rows reproduced by replay.py
r4 = lambda x: f"{math.floor(x * 1e4 + 0.5 + 1e-9) / 1e4:.4f}"   # round half up, 4 decimals

n_ok = 0
print("1. Table 5 'Proposed (on average)' rows against the means of Table 4")
for size in ("256 × 256", "512 × 512", "1024 × 1024"):
    grp = [r for r in T4 if r["Image Size"] == size]
    pub = next(r for r in T5 if r["Image Size"] == size and r["Index"].startswith("Proposed"))
    for col in ("NPCR", "UACI"):
        tot = sum(Decimal(r[col]) for r in grp)                    # exact decimal arithmetic
        m = tot / len(grp)
        even = str(m.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN))
        up = str(m.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
        tie = " (an exact tie)" if m * 100000 % 10 == 5 and m * 100000 % 1 == 0 else ""
        n_ok += even == pub[col]
        print(f"   {size:>11} {col}: mean of Table 4 rows {grp[0]['Row']}-{grp[-1]['Row']} "
              f"({len(grp)} images) = {m:.6f}{tie}; rounded {even} (ties to even), {up} (ties up); "
              f"Table 5 prints {pub[col]}")
print(f"   {n_ok} of 6 Table 5 averages equal the Table 4 means rounded to 4 decimals with ties to even.")
m3 = np.mean([float(r["NPCR"]) for r in T4 if int(r["Row"]) in (3, 4, 5)])
print(f"   256 × 256 NPCR over the reproduced rows 3-5 only = {m3:.5f}: the Table 5 average uses rows 1-2 too.")

print("\n2. NPCR is a count of changed pixels over m x n pixels: can each printed value be 100*k/(m*n)?")
side = {"256 × 256": 256, "512 × 512": 512, "1024 × 1024": 1024}
for size in side:
    N = side[size] ** 2
    print(f"   {size}: one changed pixel moves NPCR by {100 / N:.7f} percentage points")
    for r in (r for r in T4 if r["Image Size"] == size):
        p = float(r["NPCR"])
        ks = range(math.floor((p - 1e-4) * N / 100), math.ceil((p + 1e-4) * N / 100) + 1)
        rnd = [k for k in ks if abs(100 * k / N - p) <= 0.5e-4 + 1e-12]          # rounded to 4 dp
        trc = [k for k in ks if 0 <= 100 * k / N - p < 1e-4]                     # truncated to 4 dp
        rgb = [k for k in range(3 * ks.start, 3 * ks.stop) if abs(100 * k / (3 * N) - p) <= 0.5e-4 + 1e-12]
        tag = "reproduced" if int(r["Row"]) in REPRODUCED_NPCR else "NOT reproduced"
        print(f"     row {r['Row']:>2} {r['Image Name']:>8} {r['NPCR']}: k = {rnd or trc or '-'}"
              f"{'' if (rnd or trc) else '  <- no whole pixel count gives this value'}"
              f"{'' if rgb else ' (nor for 3 colour channels)'}  [{tag}]")
for size, rows in (("256 × 256", (1, 2, 3, 4, 5)), ("512 × 512", (6, 7, 8, 9, 10, 11))):
    N = side[size] ** 2
    bad = []
    for r in T4:
        if int(r["Row"]) in rows:
            p = float(r["NPCR"])
            ks = range(math.floor((p - 1e-4) * N / 100), math.ceil((p + 1e-4) * N / 100) + 1)
            if not any(abs(100 * k / N - p) <= 0.5e-4 + 1e-12 or 0 <= 100 * k / N - p < 1e-4 for k in ks):
                bad.append(int(r["Row"]))
    print(f"   {size}: rows not expressible as a whole pixel count: {bad or 'none'} "
          f"(a random 4-decimal value is expressible with probability about {min(1, 1.5e-4 / (100 / N)):.2f})")

print("\n3. Row 1 NPCR and the stated ideal")
print(f"   Table 4 row 1 NPCR = {T4[0]['NPCR']}; the text's ideal NPCR is 99.6094; "
      f"100*255/256 = {100 * 255 / 256:.6f}; 100*65280/65536 = {100 * 65280 / 65536:.6f}")

print("\n4. Ranges of the reproduced cells")
for col, rows, lo, hi in (("NPCR", REPRODUCED_NPCR, 99.59, 99.59 + 0.0652), ("UACI", set(range(1, 16)), 33.45, 33.51)):
    v = [float(r[col]) for r in T4 if int(r["Row"]) in rows]
    print(f"   {col}: {len(v)} cells, {min(v):.4f} to {max(v):.4f}; recipe range [{lo:.4f}, {hi:.4f}); "
          f"mean {np.mean(v):.4f}")

print("\n5. Table 3 (key sensitivity) against Table 4")
for r in T3:
    v = r["Pixel Difference Ratio"].rstrip("%")
    same = [f"row {t['Row']} {t['Image Name']}" for t in T4 if t["NPCR"] == v]
    print(f"   {r['Figure']}: {r['Pixel Difference Ratio']:>8}  equal to Table 4 NPCR: {', '.join(same) or '-'}")

print("\n6. NPCR rows 1-2 (99.6094, 99.6017) and the seed-5489 stream (this check uses the generator)")
u = np.random.RandomState(5489).random_sample(20000)
g = 99.59 + 0.0652 * u
print(f"   positions 314-315 (just before the reproduced block) print as "
      f"{math.ceil(g[314] * 1e4 - 1e-8) / 1e4:.4f}, {math.ceil(g[315] * 1e4 - 1e-8) / 1e4:.4f}")
for rule, f in (("ceil", lambda x: np.ceil(x * 1e4 - 1e-8) / 1e4), ("round", lambda x: np.floor(x * 1e4 + 0.5) / 1e4),
                ("floor", lambda x: np.floor(x * 1e4 + 1e-8) / 1e4)):
    pr = f(g)
    pairs = np.where((np.abs(pr[:-1] - 99.6094) < 1e-7) & (np.abs(pr[1:] - 99.6017) < 1e-7))[0]
    print(f"   {rule}: consecutive positions printing as 99.6094, 99.6017 in the first 20,000 draws: "
          f"{pairs.tolist() or 'none'}")

print("\n7. The text's summary statements against Tables 4 and 5")
avg = {(r["Image Size"], c): r[c] for r in T5 if r["Index"].startswith("Proposed") for c in ("NPCR", "UACI")}
print(f"   Abstract: average NPCR and UACI 'being 99.6137 and 33.4783'; Table 5 256 × 256 average = "
      f"{avg[('256 × 256', 'NPCR')]}, {avg[('256 × 256', 'UACI')]}")
ideal = {"NPCR": Decimal("99.6094"), "UACI": Decimal("33.4635")}
for col in ("NPCR", "UACI"):
    v = Decimal(avg[("512 × 512", col)])
    print(f"   Section 5.3.1, 512 × 512: Table 5 average {col} {v} - ideal {ideal[col]} = {v - ideal[col]:+} "
          f"percentage points (the text says deviations do 'not exceed 0.003%')")
dev = [(r["Row"], r["Image Name"], c, Decimal(r[c]) - ideal[c]) for r in T4 if r["Image Size"] == "512 × 512"
       for c in ("NPCR", "UACI")]
big = [d for d in dev if abs(d[3]) > Decimal("0.003")]
print(f"   Table 4 512 × 512 cells deviating from the ideal by more than 0.003 percentage points: {len(big)} of {len(dev)}")
