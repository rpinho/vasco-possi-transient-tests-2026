# Do the POSS-I plate transients behave as the VASCO papers claim? Tests of three claims

Status: unrefereed, not peer-reviewed. A blind AI referee (OpenAI Codex in a clean room, given only this repository)
reviewed the work in two rounds (round 1: major revision; round 2: accept, with non-fatal notes, most of them applied);
its reports and audit scripts are in `referee/`. AI agents (Claude) wrote and ran the code at the author's direction.

## Summary

We tested three claims by the VASCO team (Villarroel, Solano, Bruehl and coauthors) about transients on 1949–1957
POSS-I red plates. Inputs: the public catalog of 107,875 transients on 635 plates (SVO `vanish-bruehl26`), its
63,500-point control sample, DSS plate headers, the STScI plate list and a public nuclear-test list.

How the tests were registered: FREEZE.md (commit 4c23ad2) fixed the tests, nulls and decision rules before the
primary statistics were computed. Deviations are listed in FREEZE_AMENDMENTS.md (A1–A4). This is a local git history,
not an external time-stamped registration. The H3 sealing in A2 is author-reported: the results were computed and
written to an ignored folder, and nothing outside the authors' own record shows they were not read.

| Claim | Published | Our frozen primary test | Result |
|---|---|---|---|
| Deficit of transients in Earth's shadow at GEO | 349 transients in shadow; 610 of 114,300 random points in shadow, about 576 expected transients, a 39% deficit (PASP 2025) | Per-plate shadow (umbra, 42,164 km, mid-exposure) with a plate-symmetry (dihedral) null | **Not detected.** 423 observed vs 425.1 under the null, R1 = 0.995, p = 0.49 |
| More transients near nuclear-test dates | RR 1.45 (1.10–1.90) for ±1 day (Sci Rep 2025) | Observing days only (schedule held fixed), shift-permutation null | **Not detected.** RR = 1.08, p = 0.64 |
| More aligned groups than chance | best group about 3.9σ (PASP 2025) | Line finder vs clustering-preserving null | **Inconclusive.** The null failed its own check (A3) |
| Correlation with UAP reports | Sci Rep 2025 | — | **Not tested** (UFOCAT is not public) |

"Not detected" means the frozen test did not reach p < 0.05. It is not evidence that no effect exists; the limits of
each test are given below.

What we found about the published numbers (post hoc, not part of the frozen tests):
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
  caused by the schedule, or that there is no association.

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
- H1 compares where transients sit relative to the shadow within each plate. It detected a planted glint population
  of a third of the transients 94.5% of the time. It cannot see a population whose plate-level counts, not positions,
  depend on the shadow, and with about two effective plates it is weak against small deficits.
- H2 holds the schedule fixed. It has 72% power against a 1.45 count boost and 98% at 1.68. It says nothing about
  causes.
- We did not inspect plates, test the copy-plate defect hypothesis directly (Hambly & Blair 2024), or test UAP reports.
- Nothing here says what the transients are.

## Credit
The catalogs and claims are the VASCO team's: Solano, Villarroel & Rodrigo (2022); Villarroel et al. (2025, PASP 137,
104504); Bruehl & Villarroel (2025, Sci Rep 15, 34125); Villarroel et al. (2026). Earlier critiques and replications
used different samples and methods: Watters et al. (2026, PASA) gave a schedule-only calendar RR of 1.35 and a
random-plate critique of the shadow test (their quoted RR 1.07, 1.02–1.13, is a different analysis from ours); Hayes
(2026) used a coverage-adjusted observing-night model; Doherty (2026a) replicated the calendar and shadow analyses
with different choices and Doherty (2026b) ran a pair-based line search; Hambly & Blair (2024) gave copy-plate
evidence for emulsion defects. Our additions, as far as the sources we read go: the decimal-hour clock decoding and
the control-sample clock mismatch, the count-weighted expectation at matched clocks, the within-plate symmetry null,
and a shift null that keeps the observing schedule. Full notes in PRIOR_ART.md. Data from the SVO archive of
vanishing objects in POSS I red images (Spanish Virtual Observatory, CAB CSIC-INTA) and the STScI Digitized Sky Survey.
