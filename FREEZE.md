# FREEZE — alien_vasco_1213: independent tests of three VASCO claims about POSS-I plate transients

Frozen 2026-12-13, before any transient-vs-shadow, transient-vs-test-date or alignment statistic was computed.
Post-hoc changes go to FREEZE_AMENDMENTS.md, dated, with the reason, and are flagged as post hoc in the report.

## What had been looked at before this freeze (disclosure)
- Schema and first 10 rows of the SVO transient catalog `vanish-bruehl26` (107,875 rows); per-plate time stamps
  (one per plate, 635 plates); plate ids.
- The SVO control sample (63,500 = 100 per plate): its time stamps, positions and published `in_earth_shadow` flags.
  We reproduced those flags exactly (394/394, 0 extra) with a topocentric cylinder of radius R_E = 6371 km at
  geocentric 42,164 km evaluated at the control-sample time stamps (logs/check_control_flags_confusion.log).
- DSS headers for the 635 plates and the STScI SurveyPlateList (937 POSSI-E rows). Finding: DSS/STScI `DATE-OBS`
  stores **decimal hours** written as HH:MM ("09:95" = 09:57:00). The transient catalog uses the decoded time on all
  635 plates; the control sample uses the raw HH:MM reading (0 to 39 min later; median 19 min). The decoded time
  agrees with the header hour angle (sign-flipped OBSHA) to ~6 min, i.e. it marks **exposure start**, not mid.
- Prior-art note (notes/PRIOR_ART_raw.md), including the published numbers for all three claims and the critiques
  (Watters et al. 2026; Hayes 2026; Doherty 2026a,b; Villarroel et al. 2025, 2026).
- Nothing else: no transient was placed against a shadow, a test date or a line before this file was committed.

## Data (all public)
- T: SVO `vanish-bruehl26` cone dump (data/raw/vanish-bruehl26.txt, sha256 in data/raw/SHA256SUMS), 107,875
  transients on 635 POSS-I E plates (XE002–XE643), with plate, UT time and the ML score `prob`.
- C: SVO `vanish-bruehl26-controlsample` (63,500 random points, 100 per plate).
- Plates: DSS FITS headers (data/raw/dss_headers) → data/plates.csv: decoded start time t0, exposure E (40–70 min),
  header centre (used as J2000; fits the control footprints better than B1950).
- Full plate log: STScI SurveyPlateList (937 POSSI-E exposures; decoded the same way).
- Nuclear tests: data/nuclear_tests_1949_1957.csv (176 tests, US from DOE/NV-209 Rev.16 GMT dates, USSR and UK from
  Wikipedia series pages; UTC dates; data/nuclear_tests_SOURCES.md).
- Not tested: the UAP (UFOCAT) correlation (UFOCAT is not public).

## Plate footprint and frame (used by all spatial tests)
For each plate, gnomonic coordinates (xi, eta) about the DSS header centre. Footprint centre c_p = midrange of the
100 control points in xi and eta; half-width h_p = max |xi - c_xi|, |eta - c_eta| over the controls. Footprint =
square of half-width h_p about c_p. Plates whose control median sits > 1.5 deg from the header centre (5 plates:
XE284, XE509, XE541, XE543, XE574) are kept in the primary and dropped in a variant.

---------------------------------------------------------------------------------------------------------------
## H1. Earth-shadow deficit (claim: fewer transients inside Earth's shadow at GEO than chance)
**Geometry (primary).** Observer at Palomar (33.3563 N, 116.8650 W, 1712 m). A transient's line of sight is
intersected with the sphere of geocentric radius r = 42,164 km; the point is "in shadow" if it lies inside Earth's
**umbra** cone (R_E = 6371 km, R_SUN = 695,700 km; astropy Sun). Evaluated at **mid-exposure t0 + E/2** (decoded
clock, per-plate E). Code: src/geom.py (unit tests in tests/test_geom.py).

**Statistic.** O = number of transients in shadow (all 635 plates).

**Primary null N1 (dihedral, new).** For each plate independently, apply one of the 8 symmetries of the square
(rotations by 90 deg, reflections) to all its transients about c_p, chosen at random; recompute O. 20,000 draws.
This keeps every plate's own transient count, clustering, radial and edge/corner profile, and keeps the real shadow;
it breaks only the link between where the transients are and where the shadow is.
  - R1 = O / mean_N1(O); z1 = (O - mean)/sd; p1 = P_N1(O_null <= O) (one-sided, deficit) and two-sided.
**Secondary null N2 (uniform).** E_unif = sum_p n_p f_p, f_p = shadowed fraction of the plate footprint
(20,000 uniform points per plate). R2 = O / E_unif with a 95% CI from a plate-block bootstrap (10,000 resamples of
plates). This is the PASP-style comparison (their 6x6 deg uniform points), with our footprint and clock.
**Tertiary N3 (controls).** R3 = O / sum_p n_p (k_p/100), k_p = controls in shadow under the same geometry.

**Decision (primary).** "Deficit holds" if p1 < 0.05 (one-sided) and the 95% interval of R1 (from N1 quantiles,
O / quantiles of O_null) lies below 1. "No deficit detected" if p1 >= 0.05. We also state whether the published
39% deficit (R = 0.61) is inside our N1 interval. The R2 vs R1 comparison tells how much of a uniform-null deficit
comes from the transients' within-plate spatial distribution.

**Variant swarm (all reported, no best-case selection).** 2,000 N1 draws each:
- r (geocentric km): 6371+1000, 6371+5000, 15,000, 20,000, 25,000, 31,371 (25,000 km alt), 35,000, 42,164,
  60,000, 80,000, 120,000;
- shadow model: umbra (primary), cylinder R_E (the VASCO control-sample model), penumbra;
- clock: start t0, mid (primary), end t0+E, and the control-sample clock (raw HH:MM misreading);
- "mixed clock": transients at decoded start, expectation from controls at the control clock (to measure what a
  clock mismatch alone does);
- catalog cuts: all; prob > 0.5; prob > 0.7; prob <= 0.5; within 2 deg of the footprint centre; Dec > 0;
  drop the 5 off-centre plates; drop the plate with the most transients;
- also r = 42,164 and 25,000 km with the published Villarroel 2026 quality cut (prob > 0.7, 100 < RA < 250,
  Dec > 3).
Reported as a table of (O, mean null, R1, p1, R2) for every cell.

**Controls (must pass before H1 counts).**
- C1a planted glints: synthetic catalogs = one N1 draw of the real catalog (shadow-blind positions, real
  clustering) with a fraction g of the transients replaced by "glints": uniform points in the footprint kept only
  if sunlit under the primary geometry. g in {0, 0.1, 0.2, 0.33, 0.5}; 200 catalogs each; 1,000 N1 draws each.
  Pass: detection rate (p1 < 0.05) >= 0.8 at g = 0.33 (the published "one-third are glints") and recovered R1
  within 0.05 of the injected expectation (1 - g x shadow share of the replaced points) on average.
- C1b defect-only: synthetic catalogs from a Thomas cluster process (parents uniform in the footprint with an
  edge-weighted density rising linearly to 2x at the edge; 4 children per parent, sigma 30") with the real per-plate
  counts, no shadow dependence. Pass: false-positive rate at alpha = 0.05 in [0.02, 0.08] over 400 catalogs.
- C1c clock sensitivity control: shift the evaluation time by +/-20 min for the planted g = 0.33 catalogs
  (planted at mid) and report the loss of recovered deficit.

---------------------------------------------------------------------------------------------------------------
## H2. Nuclear-test association (claim: more transients on/near test days; RR 1.45 for +/-1 day)
**Units.** Universe U = POSSI-E plates XE001–XE643 in the STScI plate list (the VASCO search region), within
1949-11-19..1957-12-19 (the catalog's span). Observing day = UTC date of t0. A plate's count Y_p = VASCO transients
on it (0 if absent from the catalog). A day's count = sum over its plates.
**Window (primary).** A day is "in window" if a test happened on UTC day d-1, d or d+1 ([-1,+1], the published
headline). Variants: [0,0], [+1,+1], [0,+1], [0,+2], [-3,+3].
**Statistics.**
- S2a (scheduling held fixed, primary): over observing days only, RR_any = P(day has >= 1 transient | in window)
  / P(>= 1 | not in window); and RR_mean = mean transients per plate on in-window days / mean on other days.
  Primary statistic = RR_mean at the plate level (RR_any is near-degenerate if almost every plate has transients;
  reported anyway).
- S2b (replication of the published design): all calendar days in 1949-11-19..1957-04-28 (2,718 days), outcome =
  day has >= 1 transient; RR_any with Fisher p, and the same under the nulls below. Shows how much of the
  published RR comes from the observing schedule.
**Nulls (keep plate scheduling).**
- N-shift (primary): shift the whole test-date list by a common offset delta (days), wrapping inside the study
  span; delta uniform over integers with 30 <= |delta| <= span/2; all offsets enumerated. Keeps test clustering
  (campaigns) and the telescope schedule exactly.
- N-lunar: delta restricted to whole synodic months (round(k x 29.53), |k| >= 1) to keep lunar phase.
- N-year: delta = +/-1..7 years (seasonality).
- N-block: permute plate counts among plates in the same calendar month (10,000 draws).
p = two-sided fraction of null |log RR| >= observed. **Decision:** "association holds" if S2a primary p < 0.05
under N-shift with RR_mean > 1; else "not detected". S2b reported for comparison with Bruehl & Villarroel.
**Variant swarm:** windows above x test sets {all, US, USSR, UK, US Nevada, US Pacific, atmospheric only (drop
underground/cratering/safety)} x cuts {all, prob > 0.5, prob > 0.7, within 2 deg} x outcome {RR_mean, RR_any,
median-split}.
**Controls.** C2a planted: multiply counts on in-window plates by 1.45 (Poisson thinning/boosting of a null catalog
where counts were permuted among plates) — must be detected (p < 0.05) in >= 80% of 200 replicates. C2b null:
permuted-count catalogs must give p < 0.05 in 2–8% of 400 replicates.

---------------------------------------------------------------------------------------------------------------
## H3. Aligned multiple-transient groups (claim: more collinear groups than chance; best group ~3.9 sigma)
**Line finder.** Per plate, in tangent-plane arcsec: for every pair (i, j) with separation in [10", 600"] (10'),
count other transients within w = 3" of the line through i and j and lying within the 600" segment centred on the
pair's midpoint, at >= 10" from every other member; a line with >= k members (k = 3, 4, 5) counts once (members
de-duplicated: a set of points is counted once). Statistics A3, A4, A5 = number of distinct k-sets with >= k
collinear members per plate, summed over plates; plus the per-plate maximum line size.
**Nulls.**
- N-a: per plate uniform positions in the footprint, same count (200 catalogs) [Doherty-style].
- N-b (clustering-preserving, primary): friends-of-friends groups at linking length 600"; within each group every
  member keeps its distance to the group centroid but gets a random position angle; isolated points unchanged
  (200 catalogs). Isotropic clumps stay clumps, lines are broken.
**Decision.** "Excess alignments" if observed A4 (primary) exceeds the N-b null at p < 0.05 (one-sided,
(1 + #null >= obs)/(1 + 200)). Excess only under N-a and not N-b = explained by clustering. We report the
per-plate distribution and, separately, whether the excess (if any) is carried by a few plates.
**Controls.** C3a planted lines: add m = 20 planted 4- and 5-point lines (spacing 10"–120", jitter 1") to an N-b
catalog; recovery fraction must be >= 0.8 and the A4 excess must be significant in >= 80% of 100 replicates.
C3b defect-only: Thomas isotropic clusters (as C1b) at the real counts: A4 must not be significant vs N-b in more
than 8% of 100 replicates. C3c scratch-like defect (a linear streak of 6–20 points, jitter 2") is expected to
trigger the test; reported to show that alignments alone cannot tell glints from linear plate defects.

---------------------------------------------------------------------------------------------------------------
## Reporting rules
- Report every variant cell; the primary cells decide. Report numbers, intervals and p-values; no "debunked" or
  "confirmed". A null is reported as "not detected under this test", with what the test could see (C1a/C2a/C3a
  power).
- Credit the VASCO team (Villarroel, Solano, Bruehl and coauthors) for the catalogs and claims; credit Watters et
  al., Hayes, Doherty, Hambly & Blair for prior critiques and replications.
- Seeds: numpy default_rng(20261213) for everything unless stated.
