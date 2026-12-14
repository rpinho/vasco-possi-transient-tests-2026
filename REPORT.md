# Do the POSS-I plate transients behave as the VASCO papers claim? Tests of three claims

Status: unrefereed, not peer-reviewed. A blind AI referee (OpenAI Codex in a clean room, given only this repository)
reviewed version 1.0 in two rounds (round 1: major revision; round 2: accept, with non-fatal notes, most of them
applied). The v1.1 date correction was reviewed in a third round by a different referee: Anthropic Claude (Opus 5.5)
in a clean room, because Codex was over its usage limit. That is the same model family as the analysis agents, so
round 3 is less independent than rounds 1 and 2. It accepted with non-fatal notes, all applied. Reports and audit
scripts are in `referee/` (R3_REPORT.md, r3_audit/). AI agents
(Claude) wrote and ran the code at the author's direction.

**Version 1.1 (2026-12-14): plate dates corrected.** Version 1.0 used the DSS header dates, which on most plates are
the local date the night began, not the UT date: one day early on 473 of 635 plates. Ryan P. Burke (GitHub, August
2026) and Justin Omps (Zenodo 10.5281/zenodo.23405425 and .23420179, October 2026) published this, and the
decimal-hour reading of the times, before us; version 1.0 missed both. The Summary and the section "Correction (v1.1)"
give the corrected numbers. The detailed H1 and H2 sections below keep the v1.0 numbers (DSS dates) where the
correction section says so; `results/` holds the corrected outputs and `results/v1.0_dss_dates/` the v1.0 ones.

## Summary

We tested three claims by the VASCO team (Villarroel, Solano, Bruehl and coauthors) about transients on 1949–1957
POSS-I red plates. Inputs: the public catalog of 107,875 transients on 635 plates (SVO `vanish-bruehl26`), its
63,500-point control sample, DSS plate headers, the STScI plate list and a public nuclear-test list.

How the tests were registered: FREEZE.md (commit 4c23ad2) fixed the tests, nulls and decision rules before the
primary statistics were computed. Deviations are listed in FREEZE_AMENDMENTS.md (A1–A5). This is a local git history,
not an external time-stamped registration. The H3 sealing in A2 is author-reported: the results were computed and
written to an ignored folder, and nothing outside the authors' own record shows they were not read.

| Claim | Published | Our frozen primary test | Result |
|---|---|---|---|
| Deficit of transients in Earth's shadow at GEO | 349 transients in shadow; 610 of 114,300 random points in shadow, about 576 expected transients, a 39% deficit (PASP 2025) | Per-plate shadow (umbra, 42,164 km, mid-exposure) with a plate-symmetry (dihedral) null | **Not detected.** 307 observed vs 333.4 under the null, R1 = 0.92, p = 0.28 (v1.0, DSS dates: 423 vs 425.1, p = 0.49) |
| More transients near nuclear-test dates | RR 1.45 (1.10–1.90) for ±1 day (Sci Rep 2025) | Observing days only (schedule held fixed), shift-permutation null | **Not detected.** RR = 1.07, p = 0.69 (v1.0: 1.08, p = 0.64) |
| More aligned groups than chance | best group about 3.9σ (PASP 2025) | Line finder vs clustering-preserving null | **Inconclusive.** The null failed its own check (A3) |
| Correlation with UAP reports | Sci Rep 2025 | — | **Not tested** (UFOCAT is not public) |

"Not detected" means the frozen test did not reach p < 0.05. It is not evidence that no effect exists; the limits of
each test are given below.

What we found about the published numbers (post hoc, not part of the frozen tests). The bullets below are at the DSS
dates the published analyses used; the same quantities at UT dates are in "Correction (v1.1)":
- We reproduce the published 349 transients in shadow exactly (decoded start time, R_E cylinder at 42,164 km).
  There are three different expectations for that count. (1) Every plate weighted equally: 591.2 with the archive's
  control points at decoded times (published: 610 of 114,300 random points, about 576 expected). (2) Each plate's
  shadowed fraction weighted by its number of transients: 398.75, a 12.5% deficit. (3) The plate-symmetry null of our
  frozen test, at this geometry: about 378. So much of the published contrast depends on how plates are weighted.
  Counts per plate run from 1 to 4,166. Count weighting assumes each plate's count does not itself depend on how much
  of it is in shadow. If shadowed plates had fewer transients, this weighting would hide that.
- The control sample uses a different clock (see "A clock problem"). At the matched decoded time, the umbra gives a
  15.45% deficit (322 vs 380.83, count-weighted). Taking the expectation at the control clock instead raises it to
  23.49% (322 vs 420.86), so the clock mismatch adds 8.04 percentage points. We do not know whether the published
  analysis used these files.
- Over all calendar days the published nuclear-test association reproduces (RR 1.37, Fisher p = 0.03). "Palomar
  observed that day" gives RR 1.35 (p = 0.04) by itself: of the 350 window days, the same 52 have transients and
  observations, and only three observing days outside the windows had no transients. Under the shift null that keeps
  test campaigns, neither is significant (p = 0.19 and 0.18). On observing days only, the frozen test does not detect
  an association. These are contrasts in this reconstruction. They do not show that the published association is
  caused by the schedule, or that there is no association. At UT plate dates the calendar-day contrast itself falls to
  RR 1.18 (Fisher p = 0.28).

## Correction (v1.1): plate dates in UT

**What was wrong.** The DSS and STScI `DATE-OBS` gives the UT time of exposure start (as decimal hours) but, on most
plates, the date the observing night began at Palomar. Version 1.0 used that date as the UT date. Burke (2026) and
Omps (2026) described this first; Omps derived corrected times from the 1960 Palomar plate log and checked them with
known asteroids on the plates. We did not use their tables. Our check:
- VizieR VI/25 (POSS plate data, Palomar 1960; local Pacific Standard Time with the night's starting date) gives a
  start time of PST + 8 h equal to the decoded DSS time within 0.2 min on 626 of 635 plates, and a UT date one day
  later than the DSS date on 473 of 635 (counted by rounding to whole days; four of the 473 are off by 20–25 h).
  The 9 time-of-day exceptions are XE098 and XE498 (−4 h), XE176 and XE484 (+1 h), XE274, XE342 and XE400 (−1 h),
  XE389 (−24 min) and XE217 (see below). By VI/25 the DSS date is already the UT date on 145 of 146 plates in 1953,
  5 of 6 in 1949, 6 in 1954 and 2 of 4 in 1957; for the 1949 plates VI/25's own hour angles favour one day later
  than its own dates. Three VI/25 rows differ from the headers by a year, two months and 2.3 years.
  results/date_check_VI25.csv lists every plate. Omps reports 472 plates one day early in the archive; we count 473
  against the headers by rounding and did not reconcile the one-plate difference.
- The STScI plate-list Epoch column, a third source we did not use in the rule, agrees: the referee (round 3) found
  the corrected dates closer on 433 of 478 shifted plates (median |Epoch − date| 0.94 d before, 0.10 d after).
- Without VI/25, the header's own hour angle: median |HA + OBSHA| is 3.69 min on those 473 plates at the DSS date and
  0.42 min one day later (sidereal time drifts 3.94 min per day). On the others it is 0.40 min at the DSS date. The
  3.50 min median that version 1.0 reported was this one-day error.

**Rule (A5).** (The rule text was committed before the rerun; its code and the fallback addendum were committed with
the results, so "fixed before any corrected statistic" is author-reported, like the A2 sealing.) Each plate's UT start is the decoded DSS time plus d days, d in
{−1, 0, +1}, chosen to minimise |HA + OBSHA| (src/datefix.py). This gives +1 on 478 of the 635 catalogue plates, 0 on
154 and −1 on 3; median residual 0.41 min. For the H2 plate list (644 plates including XE001A/B) the same rule runs
on the STScI plate-list hour angles where there is no DSS header. The observing span moves to 1949-11-20..1957-12-20.
Weak points of the rule (most found by the round-3 referee):
- Two plates have header hour angles that fit no date (best residual > 30 min) and take the year's majority
  convention (+1). XE217's DSS header is a copy of XE001A's plate-list record (same DATE-OBS, hour angle, zenith
  distance and airmass); VI/25 and the Epoch column put it on 1950-05-16 05:03 UT, so it stays about 2.3 years off, as
  it was in v1.0 and in the published catalogue. It is outside the GEO screen, so H1 is unaffected; its 174
  transients sit on the wrong night in H2. XE389 has a malformed DATE-OBS; VI/25 and Epoch give 0, the fallback +1.
- A −1 shift contradicts the convention itself (the night-start date is never after the UT date). On all three −1
  plates VI/25 and Epoch disagree: XE255 should be 0; XE584 and XE587 should be +1, so the rule is two days off there.
  On XE584 the residuals at −1 and 0 tie (−2.0 and +2.0 min). XE001B (no transients) also gets −1, at 22.9 min.
- 13 plates keep a residual above 1.97 min (half the daily drift) at the chosen shift, and 11 above 4 min (XE284
  13.7, XE543 12.4, XE509 12.0, XE055 9.1, XE541 8.3, XE574 7.6 min, ...). On these the header cannot choose the date;
  the rule picks +1 on all of them, and VI/25 disagrees on XE541 and XE574. The 30-minute fallback threshold is far
  looser than the 3.94 min/day signal.
- In all, the header rule and VI/25 differ on 17 plates: 12 by one day (XE010, 255, 321, 389, 464, 468, 471, 472,
  541, 562, 574, 636), 2 by two days (XE584, XE587) and 3 gross VI/25 mismatches (XE217, XE498, XE603). On the 1949
  plates among them VI/25's own hour angle agrees with the header.
- Sensitivity (referee, round 3): dating these 14 plates from VI/25 (the 13 clean disagreements plus XE389 at 0) and
  XE217 at its VI/25 date gives H1 307 vs 335.7, R1 = 0.914, exact p = 0.24; H2 RR 1.07, shift p = 0.70;
  calendar-day RR 1.15, Fisher p = 0.37. The verdicts do not depend on the disputed plates.
The control sample's times get the same day shift; their 0–39 minute clock offset is unchanged.

**What changed (frozen tests, same code, draws and seeds).**

| | v1.0 (DSS dates) | v1.1 (UT dates) |
|---|---|---|
| H1 primary: O vs null mean, R1, exact p | 423 vs 425.1, 0.995, 0.494 | 307 vs 333.4, 0.921, 0.278 |
| H1 null range of R1 (central 95%) | 0.887–1.119 | 0.806–1.066 |
| H1 R2 (uniform), R3 (control sample) | 1.016, 1.001 | 0.934, 0.844 |
| Plates screened in at GEO; with shadowed area; changing under the symmetries | 12; 9; 7 | 10; 6; 5 |
| Effective number of plates (largest variance share) | 2.0 (XE415 68%) | 1.2 (XE415 92%) |
| Leave one plate out, R1 range | 0.947–1.112 | 0.875 (without XE422) – 1.007 (without XE415) |
| Control C1a: detection at g = 0.33 | 94.5% | 97% |
| Control C1b: false-positive rate (400 catalogs) | 6.25% | 5.5% |
| H1 variants: cells with p < 0.05 for a deficit (of 348) | 24 (23 at 25,000 km), smallest p 0.0045 | 4 (2 at 8,629 km, 2 at 18,629 km), smallest p 0.016 |
| H1 variants at GEO: p < 0.05; R1 range | 0 of 120; 0.81–1.06 | 0 of 120; 0.82–1.00 |
| H2: plates, observing nights | 644, 313 | 644, 320 |
| H2 primary RR_mean, shift p (lunar, year, block) | 1.084, 0.64 (0.60, 0.67, 0.52) | 1.071, 0.69 (0.73, 0.73, 0.44) |
| H2 in-window nights (plates) | 52 (112) | 47 (96) |
| H2 RR_any, median split | 1.01 (p 0.49), 1.11 (p 0.54) | 1.01 (p 0.64), 1.00 (p 0.99) |
| H2 controls: false-positive rate; power at 1.45 (1,000 replicates) | 3.7%; 73% | 5.2%; 72% |
| H2 power curve, RR 1.2 / 1.45 / 1.68 | 18% / 72% / 98% | 18% / 71% / 97% |
| H2 variants: shift p < 0.05 (of 492 testable) | 21, smallest p 0.020 | 29, smallest p 0.010 |

The H1 variant pattern at 25,000 km that version 1.0 reported as exploratory does not survive the correction: with UT
dates no cell there reaches p < 0.05. The 4 cells that do are all at the end-of-exposure clock with no catalog cut, at
8,629 km (umbra, penumbra) and 18,629 km (cylinder, penumbra), R1 = 0.92–0.98, p = 0.016–0.050; none passes the
Bonferroni threshold (0.00014). In the H2 variants the significant cells are again small subsets in both
directions: Pacific tests (RR 2.1–13.9 on a few plates), UK tests (0–0.16), USSR tests (0.55–0.84) and four US or
Nevada cells (1.17–1.92, three of them within 2° of the plate centre). Nothing here changes a verdict.

**Published numbers at UT dates (post hoc).**
- Shadow count in the published geometry (decoded start time, R_E cylinder at 42,164 km): 349 at the DSS dates (the
  published number, reproduced exactly), 286 at UT dates. Expectations at UT dates: 492.7 with every plate weighted
  equally (ratio 0.58), 336.1 count-weighted (14.9% deficit; 398.75 and 12.5% at DSS dates). Omps (2026) found that
  the VASCO-ML code's ratio stays at 0.64 with corrected dates and that a plate-by-plate expectation gives 0.91.
- Clock mismatch at UT dates: umbra at the decoded start time 264 vs 314.87 count-weighted (16.2% deficit); taking the
  expectation at the control sample's clock, 333.86 (20.9%). At DSS dates these were 15.45% and 23.49%.
- Calendar-day replication with UT plate dates (2,717 days, 1949-11-20..1957-04-28): 47 of 350 window days vs 269 of
  2,367 other days have transients, RR = 1.18, Fisher p = 0.28, shift-null p = 0.47; "Palomar observed that day"
  alone gives RR = 1.17 (p = 0.29). The day after a test: 1.11 vs 1.09 from the schedule. At DSS dates this was
  RR 1.37, Fisher p = 0.03. The test dates are UTC, so the UT plate dates are the matched pairing. We do not know
  which date convention the published analysis used for plates or tests, so this does not show that the published
  number came from the date error.
- The 25,000 km cluster of v1.0 came from misdated geometry; it is not evidence for or against any altitude, and the
  4 cells significant at UT dates are just as exploratory.
- `ctrl/cylinder` in results/diag_weighting.json mixes the archive's flags (DSS dates) with UT-date counts and is not
  used; src/check_control_flags.py stays at the DSS dates on purpose, because it reproduces the archive's own flags.
- The independent shadow cross-check in crosscheck/ uses the catalog's own timestamps (DSS dates) and checks the
  geometry, not the dates; it was not rerun.

## Data

- Transients: SVO archive `vanish-bruehl26`, 107,875 rows (RA, Dec, plate, UT time, ML score `prob`), 635 POSS-I E plates
  XE002–XE643, downloaded 2026-12-13. We take this to be the set used in PASP 2025 and later papers (matching sample sizes, including
  the 106,339 rows with Dec > 0; the SVO page does not say), not the 5,399-source catalog
  of Solano et al. (2022), which is a different selection.
- Control sample: SVO `vanish-bruehl26-controlsample`, 100 random points per plate with published `in_earth_shadow`.
- Plates: DSS FITS headers for all 635 plates (STScI) and the STScI SurveyPlateList (937 POSSI-E exposures).
- Nuclear tests: 176 tests on 170 distinct UTC dates, 1949-11 to 1957-12 (US from DOE/NV-209 Rev. 16, GMT; USSR and UK
  from Wikipedia series pages; data/nuclear_tests_1949_1957.csv and data/nuclear_tests_SOURCES.md). 31 Soviet times
  are unknown and the June 1956 dates have a source discrepancy (documented there); the dates are UTC as best we can
  assign them, not all verified.
- Checksums: data/raw/SHA256SUMS (the SVO dumps) and data/SHA256SUMS_ALL.txt (every tracked data file).

### A clock problem in the plate times
(v1.0 text; see "Correction (v1.1)" for the date part, found first by Burke 2026 and Omps 2026.)
The DSS and STScI `DATE-OBS` field stores **decimal hours written as HH:MM**: "09:95" means 09:57:00. 239 of the 635
plates have "minutes" of 60 or more. The transient catalog decodes this on all 635 plates. The control sample uses the
raw HH:MM reading, 0 to 39 minutes later (median 19.2 min). Our geometry reproduces the control sample's shadow flags
exactly (394 of 394, none extra) with a topocentric cylinder of radius 6,371 km at 42,164 km, evaluated at the control
sample's own times.

Which instant the decoded time marks: with the header hour angle sign-flipped (OBSHA), the median |HA + OBSHA| is
3.50 min at the decoded time, 16.53 min at the raw reading and 21.28 min at decoded time plus half the exposure. So the
decoded time is close to the time the plate's hour angle was recorded, most likely exposure start; we treat that as an
assumption. Exposures run 40–70 minutes (per-plate values from the headers). Our frozen primary uses mid-exposure.

## H1. Earth-shadow deficit

(Numbers in the H1 and H2 sections are version 1.0, at the DSS dates. Their v1.1 values are in the table in
"Correction (v1.1)"; the methods are unchanged.)

**Frozen primary.** Topocentric line of sight from Palomar to a point at geocentric 42,164 km, inside the umbral cone,
at mid-exposure. Statistic O = transients in shadow. Null N1: for each plate independently apply one of the 8
symmetries of the square plate (rotations by 90°, reflections) to its transients about the footprint centre (the
midrange of the control points); the p-value is exact by convolution and agrees with 20,000 draws. The null keeps each
plate's count and its pattern of distances, and asks only whether the pattern sits where the shadow is more or less
often than its rotated and reflected copies would.

What N1 assumes and cannot see: it treats the 8 orientations of each plate's pattern as equally likely when there is no
shadow effect. Real plate features that are not symmetric (gradients, scan artefacts, sky-dependent incompleteness)
can break this. A plate entirely inside the shadow contributes the same count in every orientation, so a lower count on
such plates, or any plate-level suppression of counts, is invisible to N1. 3,178 transients on 401 plates lie outside
the square footprint estimated from the control points; 11 of the 423 shadow hits are among them.

**Controls (passed).** Planted glints (a fraction g of transients replaced by uniform sunlit points): p < 0.05 in 94.5%
of 200 catalogs at g = 0.33 (the published "one third are glints"; the frozen control criterion). Requiring also that
the upper end of the R1 null range be below 1 gives 84% (referee R2's replay). The recovered R matches the expected ratio
(1−g)M/[(1−g)M + gB] (M = 425, B = 271.14) at every g: 0.934 / 0.862 / 0.762 / 0.610 recovered vs 0.934 / 0.862 /
0.761 / 0.611 expected at g = 0.1 / 0.2 / 0.33 / 0.5. At g = 0 the false-positive rate was 18/200. Defect-only Thomas
cluster catalogs: 25 of 400 (6.25%) at α = 0.05. A 20-minute clock error after mid-exposure cuts detection at g = 0.33
from 92% to 63%. These controls use uniform, instantly sunlit glints and a symmetric cluster model; they do not cover
every possible glint population or real plate masks.

**Result.** O = 423, null mean 425.1 (sd 27.3), R1 = 0.995, one-sided p = 0.494 (exact). The central 95% of the null
corresponds to R1 between 0.887 and 1.119; this is the null range, not a confidence interval for a deficit. The uniform
expectation gives R2 = 1.016 and the control sample gives R3 = 1.001.

**Few plates carry the test.** At GEO, 12 plates pass our (deliberately generous) shadow screen; 9 have shadowed
area, 8 have transients in shadow and 7 change count under the symmetries. XE422 (122 transients) lies entirely
inside the shadow and contributes a constant. Most of the null variance comes from XE415 (68%: 336 transients, 183 in
shadow vs a null mean of 209.0) and XE356 (17%: 102 transients, 33 vs 13.4), then XE413 and XE369. The effective
number of plates (inverse sum of squared variance shares) is 2.0. A test this narrow is weak against small deficits.

**Robustness (post hoc, results/h1_robust_posthoc.json).** Symmetry centre at the DSS header centre: R1 = 0.994,
p = 0.50. Earth radius 6,378 km or 6,471 km: R1 = 1.000 and 1.004. Leaving out one of the 12 plates at a time: R1 from
0.947 (without XE356, p = 0.25) to 1.112 (without XE415).

**Variant swarm (348 cells: results/h1_variants.csv and results/h1_variants_spatial.csv).** Shadow altitudes
1,000–113,629 km, umbra / cylinder / penumbra, four clocks (start, mid, end, control-sample clock); at GEO and 25,000 km
altitude also catalog cuts (prob > 0.5, prob > 0.7, prob ≤ 0.5, dropping the 5 off-centre plates, dropping the largest
plate) and spatial cuts (within 2° of the plate centre as a square and as a disk, Dec > 0, and the Villarroel et al.
2026 quality cut). After R1 the spatial-cut rows were recomputed with the uniform points and controls restricted to the
same sky region (96 rows); the 72 earlier spatial rows in h1_variants.csv used the whole footprint and are superseded.
- At GEO, 0 of 120 cells give p < 0.05 for a deficit; R1 runs from 0.81 to 1.06.
- Over all 348 cells, 24 give p < 0.05 for a deficit (6.9%; cells are correlated, so 5% is only a rough reference).
  23 of them are at 25,000 km altitude, mostly with the `prob` cuts or the central 2°, and mostly at the end-of-exposure
  clock: R1 = 0.80–0.97. Villarroel et al. (2026) fitted an altitude near 20,000–25,000 km to this catalog, so this
  altitude is not an independent choice. Counts use exact p for the 96 spatial rows and 2,000-draw p elsewhere; exact p throughout also gives 25 cells. The
  smallest exact p is 0.0045 (umbra, end clock, within 2° as a disk); the
  same cut as a square gives 0.0064, and with the cylinder 0.0051 (square) and 0.044 (disk). The Bonferroni threshold
  for 348 cells is 0.00014, which no cell reaches. We report this as an exploratory pattern.
- One cell gives an excess at two-sided p < 0.05.
- The Villarroel et al. 2026 quality cut leaves 17 transients in shadow, all on the fully shadowed plate XE422 at GEO
  (N1 cannot test it), and 17 on one plate at 25,000 km (start clock, exact p = 0.63; 19 on two plates at mid-exposure,
  p = 0.13).

## H2. Nuclear-test association

**Frozen primary.** Units are the 644 POSSI-E plates XE001–XE643 (including XE001A and XE001B) taken in
1949-11-19..1957-12-19: 313 observing nights, 9 plates with no VASCO transients (we cannot tell searched-and-empty
plates from plates outside the search). A night is "in window" if a test happened on the UTC day before, the same day
or the day after. Statistic: mean transients per plate on in-window nights over the mean on other nights (RR_mean).
Null: shift the whole test calendar by a common offset (2,894 unique offsets, |δ| ≥ 30 days; test dates wrap inside the
span and windows are clipped at its ends; the 1957-12-28 test is outside the span and is dropped). This keeps test
campaigns and the telescope schedule. Sensitivity nulls: whole lunar months (98), whole years (14, so p cannot go below
1/15), and a within-month permutation of plate counts. These assume exchangeability that is only approximate.

**Controls.** False-positive rate 3.7% (1,000 permuted catalogs, passed). A planted count boost of 1.45 on in-window
plates was detected in 73% of 1,000 replicates, below the frozen 80% (FAILED; amendment A1, written before the real
test-date pairing was evaluated, though the controls had already used the real dates with permuted counts). Power
against a count boost: RR 1.2: 18%, 1.45: 72%, 1.68: 98%, 2.0: 100%. This is power for the count ratio; it is not
power against the published binary calendar-day RR of 1.45.

**Result.** RR_mean = 1.084 on 52 in-window nights (112 plates); shift-null p = 0.64, lunar p = 0.60, year p = 0.67,
block p = 0.52. The any-transient ratio (RR_any = 1.01, p = 0.49) is near-degenerate because almost every observing
night has transients. The median-split outcome (share of plates above the median count) gives RR = 1.11, p = 0.54.

**Replicating the published design.** Over all 2,718 calendar days (1949-11-19..1957-04-28, outcome = day has a
transient): 52 of 350 window days vs 257 of 2,368 other days, RR = 1.37, Fisher p = 0.03 (published: 1.45,
p = 0.008, with 124 above-ground test dates; our list has 125 test dates of broader scope in that period).
"Palomar observed that day" gives RR = 1.35, Fisher p = 0.04. The day after a test: RR = 1.59 vs 1.57 from the
schedule alone. Fisher's test treats days as independent; under the shift null, which keeps campaigns together,
p = 0.19 (transients) and 0.18 (schedule alone).

**Variant swarm (504 cells, 492 testable; results/h2_variants.csv, h2_variants_within2.csv).** Six windows × seven
test sets (all, US, USSR, UK, Nevada, Pacific, atmospheric) × four cuts (all, prob > 0.5, prob > 0.7, within 2°) ×
three outcomes (RR_mean, RR_any, median split). 21 of 492 testable cells give shift-null p < 0.05 (4.3%; smallest
p = 0.020), in both directions: UK tests give ratios of 0–0.16 on 3–5 plates, USSR tests 0.58–0.79, Pacific tests
2.7–7.6 on 3 plates, and US or Nevada tests 1.18–1.94 on 16–110 plates for some windows and cuts. 12 cells have no plate in window and cannot be tested.

The "atmospheric" test set drops underground and underwater tests and zero-yield safety shots (underwater was added
after R1); the "Nevada" and "Pacific" sets are geographic filters on the site and longitude columns.

## H3. Aligned multiple-transient groups: inconclusive

**Frozen design.** Per plate, every pair of transients 10"–600" apart defines a line; other transients within 3" of
it, inside the 600" segment and at least 10" apart along it join it; maximal sets of ≥ 3, 4, 5 members are counted
(A3, A4, A5; primary A4). Nulls: N-a uniform positions in the footprint; N-b (primary) friends-of-friends groups at 600"
whose members keep their distance to the group centroid and get random position angles. 200 draws each.

**Why it is inconclusive (A3, recorded before the results were read).** N-b was meant to keep the catalog's
clustering and break only lines. It does not: pairs closer than 10" go from 79 in the real catalog to 426–471 in N-b
catalogs, and pairs within 600" fall from 228,655 to about 129,000. A null that changes the pair densities cannot
test alignments built from those pairs. The planted-line
control (C3a) also failed: lines were recovered 98.5% of the time, but A4 detected 20 planted lines in only 17% of
catalogs (frozen threshold 80%). Power (A2, against a fixed N-b reference): A4 detected 20 / 50 / 100 / 200 planted lines in 7 / 37 / 50 / 50 of 50
simulations; the longest line on any plate detected them in 1–2 of 50.

**Descriptive numbers (no inference).** The real catalog has 17,873 sets of ≥ 3, 1,329 of ≥ 4 and 71 of ≥ 5
members; the longest line has 6. N-a (uniform) catalogs average 488.7 / 5.1 / 0.045 and N-b catalogs 4,353.6 / 253.6
/ 13.8. 28 plates have a set of ≥ 4. The counts are concentrated: XE524, the plate with the most transients (4,166),
holds 979 of the 1,329 four-point sets (74%), and ten plates hold 97% (results/h3_per_plate.csv). Without a valid
null, these numbers do not show whether the alignments are more than chance. The defect-only control (C3b) had not
finish: it ran for 2.5 hours on a heavily loaded machine and was stopped, since it could not change the inconclusive
result.

**Finder limits.** The greedy spacing step can miss equally maximal sets: collinear points at x = 0, 20, 25, 50, 90"
give only (0, 20, 50, 90), and points (0,0), (9.9,2), (50,0), (90,0) give only a triple. Both cases are pinned in
tests/test_regressions.py. A catalog-wide count also differs from the published approach, which assessed selected
candidates and inspected images.

## What these tests could and could not see
- H1 compares where transients sit relative to the shadow within each plate. At UT dates it detected a planted glint
  population of a third of the transients 97% of the time (94.5% at the DSS dates). It cannot see a population whose
  plate-level counts, not positions, depend on the shadow, and with about one effective plate (XE415 carries 92% of
  the null variance) it is weak against small deficits.
- H2 holds the schedule fixed. At UT dates it has 71% power against a 1.45 count boost and 97% at 1.68. It says
  nothing about causes.
- We did not inspect plates, test the copy-plate defect hypothesis directly (Hambly & Blair 2024), or test UAP reports.
- Nothing here says what the transients are.

## Credit
The catalogs and claims are the VASCO team's: Solano, Villarroel & Rodrigo (2022); Villarroel et al. (2025, PASP 137,
104504); Bruehl & Villarroel (2025, Sci Rep 15, 34125); Villarroel et al. (2026). Earlier critiques and replications
used different samples and methods: Watters et al. (2026, PASA) gave a schedule-only calendar RR of 1.35 and a
random-plate critique of the shadow test (their quoted RR 1.07, 1.02–1.13, is a different analysis from ours); Hayes
(2026) used a coverage-adjusted observing-night model; Doherty (2026a) replicated the calendar and shadow analyses
with different choices and Doherty (2026b) ran a pair-based line search; Hambly & Blair (2024) gave copy-plate
evidence for emulsion defects. The decimal-hour reading of the DSS DATE-OBS, and the finding that its date is usually
the local date the night began rather than the UT date, were published before us by Ryan P. Burke (GitHub
historical-plate-transient-analysis, August 2026) and Justin Omps (Zenodo 10.5281/zenodo.23405425 and .23420179,
October 2026). Version 1.0 of this report missed both and presented the decoding as ours; Omps's corrected-date
within-plate shadow test (ratio 0.98) came first. Our additions, as far as the sources we read go: the control-sample
clock mismatch, the count-weighted expectation at matched clocks (Omps's plate-by-plate expectation, ratio 0.91,
is a close relative and came first), the within-plate symmetry null,
and a shift null that keeps the observing schedule. Full notes in PRIOR_ART.md. Data from the SVO archive of
vanishing objects in POSS I red images (Spanish Virtual Observatory, CAB CSIC-INTA) and the STScI Digitized Sky Survey.
