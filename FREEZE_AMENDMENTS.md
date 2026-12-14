# FREEZE amendments (dated; each says whether it was made before or after the relevant outcome was seen)

## A1 — 2026-12-13, before any H2 statistic on real test dates (pre-outcome)
Control C2a (planted RR 1.45 on permuted counts, primary S2a statistic, N-shift null) gave a detection rate of
0.785 (200 replicates) and 0.738 (1,000 replicates; results/h2_controls_1000.json), below the frozen 0.8.
C2b (false-positive rate) passed: 0.0425 (400) and 0.036 (1,000). The heavy-tailed per-plate counts limit power.
Change: none to the decision rule. We add a power curve (planted RR 1.2, 1.45, 1.68, 2.0, 3.0; 1,000 replicates
each; results/h2_power_curve.json) and report H2 with it: a non-detection is stated as "not detected; the test had
~74% power at RR 1.45". C2a is reported as FAILED against its frozen threshold.

## A2 — 2026-12-13, before any H3 statistic on the real catalog was read (pre-outcome)
H3 primary and variants were started at the same time as the controls but write to results/sealed/ and were not
read before this amendment was committed. Control C3a: the line finder recovers 98.5% of 20 planted 4–5-point lines,
but the catalog-wide A4 count detects them in only 17% of 100 replicates (frozen threshold 80%: FAILED). The N-b
reference A4 is 251.0 ± 19.5, so 20 extra lines are about 1 sigma. Change: none to the decision rule. We add a
power curve (src/h3_power.py, results/h3_power.json): planted glint lines m = 20, 50, 100, 200, detection rate
(p < 0.05 vs the 200-draw N-b reference) for A4, A5 and the largest line on any plate, 50 replicates each.
H3 is reported with this power, and C3a as FAILED for the frozen statistic.

## A3 — 2026-12-13, H3 decision before the sealed real-catalog H3 result was read (pre-outcome for H3)
Referee R1 showed that the frozen N-b null is not clustering-preserving at small scales: pairs within 10" go from 79
in the real catalog to 426–471 in N-b draws, pairs within 100" from 8,616 to ~6,800, within 600" from 228,655 to
~129,000. A4 differences between the data and N-b can therefore come from changed local densities, not alignment. With
C3a already failed for A4 (A2), the frozen H3 test cannot support an inference either way. Decision: H3 is reported as
INCONCLUSIVE (method not validated). The sealed primary (results/sealed/h3_primary.json) is unsealed after this entry
and reported descriptively, with this caveat, not as a test. The sealed H3 variant run (14 settings, not finished) is
stopped and not reported. The defect-only control C3b is reported if it finishes. The line finder's greedy spacing rule
(it can miss equally maximal alternatives; referee counterexamples) is documented as a known limitation.

## A4 — 2026-12-13, deviations and corrections after referee R1 (post-outcome; listed for completeness)
- Glint placement (C1a/C1c): an endless loop on fully shadowed plates was fixed by dropping glints that cannot be
  placed sunlit (only XE422 at GEO). Done before C1a g > 0 results existed (commit 81885ac), not entered at the time.
- Reduced draws versus FREEZE: H1 variants use 2,000 N1 draws, 5,000 uniform points and 1,000 bootstrap draws per cell;
  H2 block permutations use 2,000 (primary any) and 1,000 (variants) instead of 10,000.
- H1 cut grid: all nine cuts were run at GEO and at 25,000 km altitude (geocentric 31,371 km); other radii use the full
  catalog only. The V26 quality cut was run at those two radii. "Within 2 deg" is a square (max |xi|,|eta| < 2 deg); a
  disk version is added as a sensitivity row.
- H1 N2/N3 for spatial cuts (within 2 deg, Dec > 0, V26 quality) now restrict the uniform points and controls to the
  same cut (previously uncut support); these rows are recomputed.
- H2 shift null: the offset list had a duplicate (-1477 = +1476 mod 2,953) and the 1957-12-28 test (outside the span)
  was wrapped in; tests are now restricted to the span first and offsets are unique. Plates XE001A/XE001B (regex
  dropped them) are now in the universe (644 plates). Zero ratios are now kept as extreme values; empty windows are
  reported as untestable. The frozen median-split outcome, missing from the first variant run, is added. S2b gets the
  shift null too. All H2 results are regenerated.
- Figures were made after the results and are labelled descriptive; Fig. 1 shows the post-hoc weighting diagnostic.
- H2 "atmospheric" test set: the frozen wording drops underground/cratering/safety tests; the first code kept the three
  underwater tests. They are now dropped too (no cratering classification is available in our list). The Nevada and
  Pacific sets are labelled by their actual filters (site name or latitude 35–38.5 N; longitude beyond 150 W/E).
- Additions after R1, all descriptive: exact convolution p-values for N1 (p1_exact_deficit), per-plate H3 counts on the
  real catalog (results/h3_per_plate.csv), and the R1 referee report with its audit scripts in referee/.
- After referee R2 (ACCEPT, non-fatal notes): S2b has only the shift null (no lunar, year or block references). H2
  median-split block permutations use 2,000 draws. H3 power uses a fixed N-b reference, not a refit per catalog. C3b
  used 20 draws and was stopped unfinished; C3c was not run. RNG seeds are offset per analysis (SEED + k). The N2
  bootstrap resamples screened plates only. The quality cut was run at 25,000 km altitude (geocentric 31,371 km), not
  at a radius of 25,000 km. The four mixed-clock rows in h1_variants.csv are diagnostics outside the 348 cells. The
  frozen H1 joint rule (p < 0.05 and the R1 range below 1) is reported next to the p-only control rate. This ledger
  summarises the main deviations; it is not a complete line-by-line inventory.

## A5 — 2026-12-14, plate dates (correction after release v1.0; written before any corrected statistic)
Prior work we missed: Ryan P. Burke (GitHub `historical-plate-transient-analysis`, 2026-08-20) and Justin Omps (Zenodo
10.5281/zenodo.23405425 and 10.5281/zenodo.23420179, Oct 2026) published the DSS decimal-hour decoding before us, and
both say the DSS date is the local date the night began, not the UT date. We checked this ourselves:
- Against the 1960 Palomar plate catalogue (VizieR VI/25, `data/raw/vizier_VI25/`), whose times are Pacific Standard
  Time with the night's starting date: the decoded DSS time matches VI/25 + 8 h to 0.2 min on every plate, and the DSS
  date is one day early on 473 of 635 plates (all years except 1953, where 145 plates already carry the UT date).
- Independently of VI/25, the header's own hour angle: median |HA + OBSHA| is 3.69 min on those 473 plates at the DSS
  date and 0.42 min one day later (3.94 min is the sidereal drift per day). On the other plates it is 0.40 min.
Rule (fixed now): each plate's UT start = decoded DSS time + d days, with d in {-1, 0, +1} chosen to minimise
|HA + OBSHA| from the header (plate list for plates without a DSS header). VI/25 is a cross-check, not an input.
Everything that depends on dates is rerun with this rule and the same code, draws and seeds: H1 controls, primary,
variants, spatial rows, robustness and weighting diagnostics, and all of H2. The VASCO catalog's own timestamps carry
the same one-day error, so "349 reproduced" remains a reproduction of the published analysis at the published
(DSS) dates; the corrected counts are reported next to it. The v1.0 results are kept in results/v1.0_dss_dates/.
A5 addendum (same day, before any corrected statistic): two plates have header hour angles that fit no date (best
residual > 30 min: XE217, 419 min, whose VI/25 match is a different night; XE389, 51 min, malformed DATE-OBS). For
those the rule falls back to the year's majority convention (+1 day; 0 in 1953). Elsewhere the header rule and VI/25
disagree on 17 plates by one day; on 4 of them (1949) VI/25's own hour angle agrees with the header, and the header
rule is kept for all 17 (results/date_check_VI25.csv, results/VI25_selfcheck.csv).
A5 results (2026-12-14, after the rerun): verdicts unchanged (H1 not detected, H2 not detected, H3 inconclusive and
not date-dependent). The numbers are in REPORT.md "Correction (v1.1)" and results/v11_summary.json.
A5 erratum (2026-12-14, after referee round 3). Three statements above are wrong in detail: the VI/25 time of day
matches on 626 of 635 plates, not every plate; VI/25 also has the DSS date already in UT on most 1949 plates, 6 in
1954 and 2 of 4 in 1957, not only in 1953; and the 17 disagreements are 12 by one day, 2 by two days and 3 gross.
XE217's DSS header is a copy of XE001A's record (its VI/25 date, 1950-05-16 UT, is right), so the fallback leaves it
about 2.3 years off. The A5 addendum and the rule code were committed together with the corrected results (91e3283);
only the A5 text predates them (238d1d5), so "before any corrected statistic" is author-reported. Details and the
referee's sensitivity run are in REPORT.md "Correction (v1.1)".

