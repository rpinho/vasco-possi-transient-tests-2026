# Prior art: VASCO / POSS-I plate transients (raw note)

This note was written before the analysis and is kept close to its original form. Where a later check corrected it, the correction is marked inline. It is a compiled reading note, not a citation-checked review: section and table numbers are given where we had them.

Compiled 2026-12-13 from arXiv abs/HTML pages, the IOP (PASP) page, PMC (Sci Rep), OUP (MNRAS), GitHub, and the SVO catalog files already in `data/raw/`. Nobody was contacted.
Markers: **[V]** = read on the primary page. **[S]** = taken from a secondary source or a truncated page, not checked in the paper text. **[OURS]** = our own check of files in `data/raw/`, not a claim from any paper.

---

## 1. Solano, Villarroel & Rodrigo 2022: the vanishing-source catalog
- **Citation:** Solano E., Villarroel B., Rodrigo C. 2022, MNRAS 515, 1380. "Discovering vanishing objects in POSS I red images using the Virtual Observatory". arXiv:2206.00907, doi:10.1093/mnras/stac1552. [V]
- **Data:** POSS-I red (E) plates, from the DSS scans made at STScI. The plate count is not stated. Fields were tiled with Aladin into 30′-radius regions. [V]
  - Exposures quoted: red 45–60 min, blue 8–10 min. Blue and red plates of the same field were taken about 30 min apart. [V]
- **Pipeline:**
  - SExtractor with DETECT_THRESH=5, SNR_WIN>30, FLAG=0.
  - Removed anything with a Gaia EDR3 or Pan-STARRS DR2 counterpart within 5″.
  - Removed diffraction spikes using USNO-B1 stars within 90′ with R<12.4 (plus a distance-dependent limit).
  - Morphology: 2<FWHM<7, ELONGATION<1.3, SPREAD_MODEL>−0.002, 2σ clipping.
  - High-proper-motion check using Gaia stars moved back to the POSS-I epoch. [V]
- **Counts:**
  - 298,165 POSS-I-only sources.
  - 288,770 matched within 5″ in other archives (mostly IR).
  - 189 asteroids (SkyBoT), 35 variables (PTF), 3,592 SuperCOSMOS artefacts, 180 high-proper-motion objects.
  - **5,399** unidentified transients remain. The step table in the paper body gives slightly different intermediate counts (9,395 → 9,206 → 9,171 → 5,579 → 5,401 → 5,399). [V]
- **No statistical test.** This is a catalog paper. It also bounds the failed-supernova rate at <1 in 10^9 (no source seen on both POSS-I and POSS-II and then vanishing). [V]
- **Data:** http://svocats.cab.inta-csic.es/vanish/ . Subsets: `vanish-possi` (5,399) and `vanish-neowise` (171,753, IR-matched; the abstract says 172,163). [V]
- **Watters et al. 2026 bookkeeping of this paper's sets:** SS=298,165 = WW 171,753 + P 126,412. The 107,875-object set "VV" is 18,537 short of SS−WW. [V]

## 2. Villarroel et al. 2025, PASP: alignments AND the Earth-shadow deficit (same paper)
- **Citation:** Villarroel B., Solano E., Guergouri H., Streblyanska A., Bruehl S., Andruk V. M., Mattsson L., Bär R. E., Mimouni J., Geier S., Gupta A. C., Okororie V., Laggoune K., Shultz M. E., Freitas R. A. Jr. 2025.
  - "Aligned, Multiple-transient Events in the First Palomar Sky Survey", PASP 137(10), 104504.
  - doi:10.1088/1538-3873/ae0afe, bibcode 2025PASP..137j4504V, CC BY 4.0. [V]
  - No arXiv version. Wikipedia says arXiv declined it. [S]
- **The shadow claim is in this PASP paper (its Section 8).** There is no separate shadow paper. [V]
- **Base catalog:** the 298,165 short-duration transients of Solano et al. 2022, on red POSS-I plates with exposures "typically 45–50 minutes". [V]

### 2a. Alignments
- **Search:** square boxes from a few arcmin up to 20′–30′ on a side; shortlist boxes were 10′×10′ to 15′×15′. [V]
- **Statistic:** Pearson correlation |α|>0.99 between RA and Dec, with no cos δ correction. [V]
- **Requirements:** at least 4 star-like transients in the DSS scan, confirmed in the SuperCOSMOS scan. [V]
- **Null:** the chance expectation μ_r from Edmunds & George (1985), using the limiting case valid when 2·d_max·p_max·n ≪ 1. For a single candidate they take P ≈ μ_r. [V]
- **Counts (Table 1):** 83 groups with r≥3, 20 with r≥4, 2 with r≥5, 0 with r≥6. [V]
- **Shortlist:** 5 northern candidates. [V]
  - Cand. 5 (5 points, 1952-07-27): μ_r≈0.0001.
  - Cand. 3 (5 points, 1954): μ_r≈0.002.
  - Cand. 4 (4 points, 1954): μ_r≈0.003.
  - The best is quoted as "~3.9σ"; elsewhere they give "between 2.5σ and 3.9σ depending on the geometry".
  - All 3-point alignments have p>0.05.
- **Not stated:** how p was converted to σ, and any correction for the number of boxes searched. [V, absent]
- **Caveat in the paper:** optical ghosting is "not fully excluded". [V]

### 2b. Earth-shadow deficit
- **Sample:**
  - Removed counterparts within 5″ in Gaia, Pan-STARRS or NEOWISE.
  - Kept Dec>0 only → **106,339** transients for the hemispheric test.
  - The plate-based test uses **107,875**. The paper itself notes the two N differ.
  - The sample was **not visually inspected**. [V]
- **Hemispheric test (Table 4):**
  - Area: northern hemisphere, 20,626.5 deg².
  - Shadow modelled at geocentric radius **42,164 km**.
  - Expected 1,223/106,339 (f_exp 0.0115±0.00033) vs observed **349** (f_obs 0.00328±0.00018) → **21.9σ**, ratio exp/obs 3.50.
  - At 80,000 km: expected 339, observed 79 → 12.7σ, ratio 4.32. [V]
  - σ method: "Poisson uncertainties for the observed and expected fractions … combined in quadrature". [V]
- **Plate-based test:**
  - 635 plates, 6°×6° each, 180 uniform random points per plate (114,300 points total), using each plate's centre and observation time.
  - At 42,164 km: 610 random points in shadow (≈0.53%) vs observed 349/107,875 (0.32%) → **~39% deficit, 7.6σ**.
  - At 80,000 km: 109 points (≈0.10%) vs 76/107,875 (0.07%) → ~26% deficit, ~2σ. [V]
- **Robustness checks:**
  - "Any time during a 50-min window starting from the recorded observation": 387 transients (0.3587%) in shadow at 42,168 km [sic], 80 (0.072%) at 80,000 km. The deficit persists. [V]
  - Edge mask (drop transients more than 2° from plate centre): ~30% deficit, 2.6σ. [V]
  - The test is "less reliable" when shadow covers more than about 5% of a plate. [V]
- **Interpretation in the paper:** about one-third of transients are solar glints from GSO objects, which brings the rate down from ~36.3 to ~12.1 per plate circle of 2° radius. [V]
- **Times:**
  - Dates come from the STScI DSS Plate Server.
  - The 50-min window starts "from the recorded observation", so the recorded time is treated as exposure start.
  - The paper never says whether the DSS time is start or mid-exposure, or how its HH:MM field is encoded. [V]
- **Code and data:** Guy Nir's `earthshadow` library. "Data will be shared on reasonable request". ASCII Tables 1–4 and the list of 83 candidates are downloadable from the journal. [V]

## 3. Bruehl & Villarroel 2025, Sci Rep: nuclear tests and UAP
- **Citation:** Bruehl S., Villarroel B. 2025, Sci Rep 15, 34125. "Transients in the Palomar Observatory Sky Survey (POSS-I) may be associated with nuclear testing and reports of unidentified anomalous phenomena". doi:10.1038/s41598-025-21620-3, PMC12537931. Published 2025-10-20. [V]
- **Transient data:**
  - **107,875** transients on POSS-I E red plates, 1949-11-19 to 1957-04-28.
  - Definition: present on the red plate, absent from the plate taken just before and from all later images, and no PS1 DR1 or Gaia DR3 counterpart within 5″. [V]
- **Days:** **2,718 calendar days** (not observing nights). A day is a "transient day" if it has ≥1 transient; there were **310** (11.4%). Per-day counts range 0–4,528. [V]
- **Nuclear-test sources:**
  - US: DOE/NV-209 Rev16 (NNSS).
  - USSR: Wikipedia's list of Soviet tests.
  - UK: chrc4veterans.uk.
  - "At least 124" above-ground tests 1951–57; tests fell on 124 days (4.6%). [V]
- **UAP source:** UFOCAT (CUFOS). Reports on 2,428 days (89.3%); duplicates from the same date and state removed. [V]
- **Windows:**
  - Primary, stated as fixed before looking at transient data: test date ±1 day.
  - Post hoc: single days at −2, −1, 0, +1, +2. [V]
- **Statistics:** χ² tests, relative risk (MedCalc), Mann–Whitney U on 5% trimmed means, Spearman, negative-binomial GLM. SPSS v29. [V]
- **Headline numbers:** [V]
  - ±1 day: 54/347 (15.6%) inside vs 255/2,371 (10.8%) outside. χ²(1)=6.94, p=0.008, **RR 1.45 (95% CI 1.10–1.90)**.
  - Single days:
    - −2: RR 1.22 (0.775–1.924), p=0.394
    - −1: RR 1.30 (0.835–2.017), p=0.253
    - 0: RR 1.37 (0.894–2.102), p=0.156
    - **+1: 18.5% vs 11.0%, χ²=6.647, p=0.010, RR 1.68 (1.145–2.472)** (the "68% day-after" figure)
    - +2: RR 1.14 (0.712–1.822), p=0.590
  - Counts inside vs outside the window: trimmed means 23.40 vs 8.55, U=431,649.5, p=0.007.
  - UAP: Spearman ρ=0.138, p=0.015 (n=310 transient days). NB GLM B=0.081, Exp(B)=1.085 (+8.5% per UAP report), p<0.001. Any UAP vs transient day (binary): χ²=2.43, p=0.12.
  - Combined-predictor GLM marginal means: 20.0 / 40.6 / 58.4.
- **Null model:** independent calendar days. There is **no adjustment for whether Palomar observed that day**, no shadow filter and no ML filter. [V]
- **Times:** the date convention (UT or local) is not stated. One example time is given in UT. Exposure is quoted as 50 min. [V]
- **Data:** the SPSS dataset is available on request. No code. [V]
- **[OURS] Reconciliation with the SVO catalog:** `vanish-bruehl26` has exactly **310** distinct UT dates. 13 rows are dated 1957-12-19 (plates XE115, XE198), which is after the stated end date. 107,875 − 13 = **107,862**, the daily-dataset N used by Doherty and Cann.

## 4. Critiques
### 4a. Hambly & Blair 2024: copy-plate emulsion defects
- **Citation:** Hambly N. C., Blair A. 2024, RAS Techniques & Instruments 3(1), 73–79. doi:10.1093/rasti/rzae004, arXiv:2402.00497. [V]
- **Data:**
  - SuperCOSMOS scans of POSS-I E glass copy plates of fields E0070 (which holds the 9 transients of 12 April 1950) and E0086 (exposed 6 days later).
  - Training labels from Gaia DR3 stars (RUWE<1.4) and PS1 DR2 galaxies.
  - E0070 counts at E<19.5: ~45,000 stars, ~27,000 galaxies, ~8,000 "bad" detections. [V]
- **Tests:**
  - Profile statistic η (prfStat): stars fall at −3 to +2.5; the 9 transients mostly at −3 to −1.
  - Random forest with classes star/galaxy/bad and 6 features (η carries about 50% of the importance), precision ~81%.
  - **9/9 transients classed as "bad"**, with probabilities 62–99%.
  - **Over 100 similar detections on E0086 that are absent on E0070.**
  - The local copy plates were inspected by eye; emulsion holes were seen but not counted. [V]
- **Conclusion:** the transients are likely emulsion artefacts, possibly holes on the intermediate copy positives used to make the atlas sets. Data are public (SSA). No code repository. [V]
- **Reply:** Villarroel, Solano & Marcy 2025, arXiv:2507.15896 (no journal ref). It argues that sub-second flashes should look sharper and rounder than seeing- and tracking-blurred stars, so the η values are expected for real flashes. [V]

### 4b. Watters et al. 2026, PASA: the main statistical critique
- **Citation:** Watters W. A., Dominé L., Little S., Pratt C., Knuth K. H., Szenher M. 2026.
  - "Critical Evaluation of Studies Alleging Evidence for Technosignatures in the POSS1-E Photographic Plates", arXiv:2601.21946 (v3, 2026-06-25).
  - Accepted in PASA [V]. Published doi:10.1017/pasa.2026.10230, 2026-07-23 [S, from Wikipedia].
- **Data:**
  - Public WW (171,753) and RR (5,399) from SVO. VV (107,875) was not public when they wrote.
  - MAPS (~90M detections) used as a comparison set. [V]
- **Plates:** 937 POSS1-E exposures; 645 have some area north of the equator.
- **Shadow re-analysis:**
  - Fixed shadow radius ≈8.69°, 50-min window, 6°×6° plate crop, `earthshadow` v1.2.0.
  - 11 plates at least partly shadowed (5 fully).
  - f_exp = 0.56%.
  - WW: N_obs 649 vs N_exp 729.8 (σ=−2.18).
  - RR: N_obs 50 vs N_exp 23.1 (σ=+3.15, an *excess*).
  - **Null:** Monte Carlo with 10^5 random draws of 11 of the 645 plates. WW p=0.52, RR p=0.96.
  - A deficit of σ≤−8 arises by chance about 30% of the time for WW. [V]
- **Spatial findings:**
  - Density rises toward plate corners and edges in WW and RR. MAPS instead peaks at the centre, as vignetting would predict.
  - Clark–Evans ρ: mode 0.89 (WW) vs 1.04 (MAPS).
  - Empty N–S strips at RA ≈87–98° and 103–107°.
  - One plate, 090R, holds 2,149 WW sources. [V]
- **Nuclear re-analysis:**
  - 937 plates over 380 nights; 368 nights (906 plates) fall in the study window. After dropping southern-only nights, at most 312 observing days are relevant.
  - SPF days: VV 310, RR 289, WW 307.
  - Normalised to 312 days, RR gives **RR 1.07 (95% CI 1.02–1.13)**, versus 1.45 claimed.
  - **The telescope schedule alone vs test windows: RR 1.35, p=0.03 (CI 1.03–1.78).**
  - 125 test dates found (Bruehl & Villarroel: 124).
  - The original 2,718-day normalisation applied to RR gives p=0.1. [V]
- **Metadata:** STScI SurveyPlateList.txt. Nothing on the DATE-OBS format or start vs mid-exposure. [V]
- **Reply:** Villarroel, Streblyanska, Bruehl, Geier 2026, arXiv:2602.15171 (v2 2026-04-30). [V]
  - RR is a 20× smaller, spatially biased subset.
  - The cos δ factor was omitted in plate assignment and time reconstruction, giving wrong times.
  - No uncertainty propagation.

### 4c. Microscopy: Yang & Villarroel 2026, arXiv:2608.26371 (CC0)
- Two candidates: XE325 (9 transients, 1950-04-12) and XE186 (3 transients, 1952-07-19), in single exposures of about 50 min. [V]
- Compared with the original glass plates and an independent copy, the sources look slightly sharper than the stellar PSF and appear on more than one copy of the field. [V]
- The authors concede that microscopy of a single feature **cannot tell a flash from an intrinsic emulsion defect**, and that a parallax test is not feasible. They state that population-level statistics are needed. [V]
- This is not a critique, but it leaves the defect hypothesis open.

### 4d. Other technique papers
- **Busko 2026, arXiv:2603.20407** (preprint, v3).
  - Hamburg 1.2-m Schmidt plates (APPLAUSE), pairs taken about 30 min apart.
  - Finds VASCO-like transients with narrower FWHM than stars.
  - No counts in the abstract. [V]
- **Busko 2026, OJAp 9, doi:10.33232/001c.172381, arXiv:2606.08319:** the transient images show a coma pattern consistent with light passing through the telescope optics. No numbers in the abstract. [V]
- **Zhitnitsky 2026, arXiv:2608.10061:** a theory paper (axion quark nuggets). No data test. [V, abstract only]

## 5. 2025–2026 preprints
### 5.1 Doherty 2026a, arXiv:2604.00056: replication of the nuclear correlation and the shadow deficit
- **Data:** the VASCO 107,875 (on request), 635 plates; daily N=107,862 over 2,718 days. Centre-of-plate subset (within 2°): 31,525 (29.2%). [V]
- **Nuclear list:** DOE/NV-209 Rev16 plus Johnston's Archive. 347 days fall inside ±1-day windows. [V]
- **Nuclear results:** [V]
  - χ²=6.47, p=0.011; RR 1.45.
  - NB IRR 1.80 (1.601–2.030) for all transients; 3.98 (3.475–4.562) for the sunlit subset.
  - Day-label permutation (10,000 shuffles, seed 42): p=0.006.
  - **Block permutations of 30/60/90 days: p=0.036 / 0.034 / 0.053.**
  - Still calendar days; no observing-night restriction.
- **Shadow method:** [V]
  - Umbra radius 6,234 km, half-angle 8.50° at GEO.
  - "In shadow" means separation <8.50° from the anti-solar point (Meeus Sun, haversine; checked against JPL Horizons on 100 dates to 0.02°).
  - Start vs mid time and exposure are not stated.
- **Shadow results:** [V]
  - 499/107,875 (0.46%) in shadow; centre-of-plate 142/31,525 (0.45%).
  - Expectations: "geometric" ~1.4% (hemisphere solid angle) and plate coverage 0.78%. Only 9/635 plates overlap the shadow (62.4 of 7,980 deg²).
  - No σ given. No per-plate random positions, despite the "Monte Carlo" label.
- **Code:** https://github.com/dca-doherty/VASCO-Replication — **404 as of 2026-12-13 [OURS]**. [V for the URL]
  - Live repos by the same author: `dca-doherty/VASCO-ML` and `dca-doherty/VASCO-challenge` [OURS].

### 5.2 Hayes 2026, arXiv:2604.04810: independent recovery of vanishing sources
- **Pipeline:** [V]
  - Detection: sigma-clipped threshold plus connected components. Calibrated: 8σ, FWHM 0.7–1.5× plate median, ellipticity <0.3. The production sweep used looser preliminary cuts (5σ, 0.5–2.0×, <0.5).
  - Registration: local affine fit, residuals 0.2–0.5″.
  - Vanished means no counterpart within 8″ on POSS-I blue AND POSS-II red, and no PS1 DR1 match within 3″.
  - Coverage: 30′ patches at 122,991 positions on 932 plates (Dec>−33°), 380 nights.
- **Counts:** 6,646,874 raw → **2,852,431** candidates (preliminary settings; the calibrated re-run has not been done). [V]
- **Recovery of Solano's 5,399:** 3,450 (63.9%) within 10″, median separation 0.94″. Of 1,883 missed in-footprint sources, about 1,010 failed the PSF filter and about 870 had no >5σ detection. [V]
- **Injection tests:** synthetic stars recovered at 79.2%; synthetic artefacts 96.7% rejected (120 trials each). False positives per field: 0.2 (random), 2.0 (same-plate), 11.5–22 (crowded fields). [V]
- **Temporal tests:** [V]
  - 126 tests (Johnston Archive).
  - Calendar days: [+1] RR 1.35 (0.91–2.00), Fisher p=0.17.
  - **NB GLM over 368 observing nights with patch coverage as exposure: ±1 d IRR 1.03 (0.89–1.18), p=0.71. All 5 windows null.**
- No code URL found. No shadow test.

### 5.3 Cann 2026a, arXiv:2604.04950: geomagnetic storm suppression
- **Data:** the Sci Rep dataset, 107,862 transients over 2,718 days. Kp from GFZ, using the maximum Kp over the previous 0–2 days. [V]
- **Transient-day rate by Kp bin:** [V]
  - Quiet: 17.4% (1,170 days)
  - Kp 5: 11.6% (456)
  - Kp 6: 14.7% (259)
  - Kp 7: 11.5% (113)
  - Kp 8–9: 2.4% (41 days, 1 transient day)
  - Cochran–Armitage Z=−3.391, p=0.0007. Fisher (Kp 8–9 vs quiet) p=0.004.
- **Post-storm, 0–4 days:** 12.6% vs 18.5%, p=0.000217. [V]
- **Nuclear logistic OR:** 1.53 (p=.009) → 1.64 with Kp → 1.70 with Kp + lunar (p=.002). [V]
  - The paper uses N=90 nuclear days, while its text cites 124 (unreconciled).
- **Null:** calendar days, as in Sci Rep. Code: arXiv ancillary file, osf.io/8ryhk. [V]

### 5.4 Cann 2026b, arXiv:2604.06234: storm-driven suppression and post-storm enhancement
- **Storms:** 6 isolated storms (Kp≥5, 25-day isolation). [V]
- **PSO-1 (days 7–21):** null, ratio 0.546, p=0.986. [V]
- **PSO-2 (days 25–45), chosen after PSO-1 failed:** recovery 103.2 vs quiet 33.4, ratio 3.09. [V]
  - Wilcoxon p=0.00066; Welch p=0.037; permutation p<0.0001.
  - Bootstrap CI for the ratio: 1.35–5.84.
- **Fisher combination:** 4.3–4.7σ (≈3.6σ with Welch). [V]
- **Altitude:** "geosynchronous altitude" comes from citing the shadow deficit; no shadow test of its own. [V]
- **Code:** osf.io/u9nas. [V]

### 5.5 Cann 2026c, arXiv:2604.16470 (v4): plate sensitivity vs Kp, an artefact control
- **Data:** DASCH DR7 (12,510 records) and MAPS POSS-I (638 field records). [V]
- **Results:** [V]
  - Harvard: limiting magnitude vs Kp, Spearman ρ=−0.011, p=0.234.
  - Palomar: NSTARS vs Kp, ρ=0.017, p=0.673.
  - Airglow bounded at ≤12% of the reported 86.2% suppression.
- **Pre-registrations:** osf.io/u9nas, osf.io/Vy4pc. [V]

### 5.6 Doherty 2026b, arXiv:2605.01190: linear alignments among high-probability candidates
- **Data:** 36,215 candidates with ML prob ≥0.50 on 635 plates and 306 nights. [V]
  - [OURS] The SVO `prob` column gives **34,973** with prob>0.5, so the score version may differ.
- **Line finder:** every pair defines a line, and sources within 3″ of it are counted. Plates with more than 80 candidates use 5,000 random pairs. [V]
- **Null:** 10,000 uniform redistributions inside each plate's RA/Dec bounding box. Only the 8 plates whose best line has ≥5 sources are tested. [V]
- **Results:** [V]
  - 7/8 plates have p<0.03 (from <0.0001 on XE296 to 0.027 on XE105).
  - No look-elsewhere correction over 635 plates.
  - Close pairs <30″: 170 vs 10.5 expected.
  - Ecliptic depletion: 18.0% vs 23.1%, χ²=368.8.
  - No defect-injection or edge test.
- **Altitude:** the shadow-profile constraint of 34,000–51,000 km is attributed to an unlisted "Doherty 2026b" (shadow-edge density rising between 6° and 8°). **That shadow-profile paper was not found on arXiv [unverified].** [V]

### 5.7 Bruehl, Doherty, Streblyanska, Villarroel 2026, arXiv:2604.18799: the ML classifier that defines `prob`
- "Machine Learning Supports Existence of Previously Unrecognized Transient Astronomical Phenomena in Historical Observatory Images". The VASCO-ML README says it is in press at Sci Rep. [V]
- **Classifier:** [V, README]
  - Ensemble of RF, GBM, XGBoost and LightGBM on 23 morphometric features (catalog plus FITS cutouts).
  - Trained on **250 human-labelled image pairs (134 real, 116 defects)**.
  - Out-of-fold AUC 0.81, sensitivity 0.71, specificity 0.71.
  - Applied to all 107,875 candidates.
- **Shadow (README, STATISTICAL_METHODS.md):**
  - Analysis set: 99,933 candidates on "276 strict observation dates (out of 370)", split into deciles.
  - "In shadow" means separation <8.50° from the anti-solar point, **"computed using the observation date"** (its time resolution is unclear).
  - Plates were rebuilt by clustering transient positions per date (complete linkage, 15°) → 626 plates.
  - Control: 100 random positions per plate = 62,600, of which 433 (**0.692%**) are in shadow.
  - D9 (top decile): 0.31% in shadow, a 55.2% deficit, binomial p=2.0e-07. D9 vs pooled D0–D8: z=2.78, p=0.003.
  - All tests are one-sided.
- **Nuclear:** date-level permutation (10,000) of probability-weighted counts over n=370 dates: ratio 1.84, p=0.024. Mann–Whitney p=0.002. 13.5% of D9 vs 8.3% of D0 fall inside a window. [V]
- **Code:** https://github.com/dca-doherty/VASCO-ML (`reproduce.py`, `expected_outputs.json`). [V]

### 5.8 Villarroel et al. 2026, arXiv:2609.05105: reflection geometry and orbital altitude
- **Samples:** [V]
  - Complete: 107,875.
  - Quality-filtered: p>0.7, 100°<RA<250°, Dec>3° → 11,418 transients and 23,814 control points.
  - **Control: 100 uniform random points per XE plate × 635 plates, in a 6°×6° field around each plate centre at the actual observing time.** This matches the SVO control sample (63,500).
- **Method:** `earthshadow`, umbra and penumbra over a grid of altitudes, deficit D = 1 − f_obs/f_control, χ² fit of the profile over 0–18°, 0–20° and 0–25°. [V]
- **Results (selected rows of Table 1):** [V]

  | Sample | Altitude | Transients in shadow | Control in shadow | Deficit D |
  |---|---|---|---|---|
  | Complete | 25,000 km | 372 | 374 | 0.573±0.031 |
  | Complete | GSO | 172 | 153 | 0.517±0.054 |
  | Quality-filtered | 35,000 km | 17 | 182 | 0.805±0.049 |
  | Quality-filtered | GSO | 17 | 153 | 0.768±0.059 |

  - 16.4σ at 35,000 km and 19.4σ at 25,000 km (quality-filtered).
  - χ² best fit at 20,000–25,000 km; overall range ~20,000–35,000 km above the surface.
- **Exposure:** "~50 min", T_exp≈3000 s. No start vs mid statement. [V]
- **Data:** the transient sample on request from E. Solano. [V]

### 5.9 Bruehl et al. 2026, arXiv:2609.09461 (v2): Earth-projected clustering
- Transients projected to the sub-point under a GEO assumption, using an ML-selected subset of the 107,875. [V, abstract only; HTML returned 404]
- Grid test on 5°×5° Earth cells vs random expectation: 16 significant hotspots. TwoStep clustering: 6 hotspots, silhouette 0.70. [V]
- Hotspots: Pacific west of Mexico, southern Gulf of Mexico, SW US. Pacific test periods map to Pacific cells. [V]
- Null details, p threshold and multiple-testing correction: [unverified, full text not read].

### 5.10 Earlier VASCO background (not re-read in detail)
- Villarroel et al. 2021, "Exploring nine simultaneously occurring transients on April 12th 1950", arXiv:2106.11780 [venue unverified here].
- Villarroel et al. 2022, "Is there a background population of high-albedo objects in geosynchronous orbits around Earth?", arXiv:2204.06091 [venue unverified]. The first GSO-glint argument.
- Solano et al. 2023, "A bright triple transient that vanished within 50 minutes", arXiv:2310.09035 [venue unverified].
- Third-party Bayesian re-analysis: github.com/euxoa/plates. [OURS]
  - Hurdle NB with a latent random walk, run on the Sci Rep xlsx (2,718 days, ~89% zeros) and on centre-of-plate counts (305 days).
  - Nuclear lag −1: +0.72, Bayesian p=0.037. Same-day and +1 not significant.
  - Calendar days again; non-observing days are zeros.

## 6. The SVO catalogs `vanish-bruehl26` and the control sample
- **URL:** https://svocats.cab.inta-csic.es/vanish-bruehl26/ . The page title and description are still placeholders ("VASCO.... TBD1 TBD2"). No paper is named, and there are no column docs apart from these tooltips: [V]
  - Time: min 1949-11-19 03:25:12, max 1957-12-19 05:36:00.
  - Prob: min 0.012682, max 0.972694.
  - ID: 1 to 107875.
- **`vanish-bruehl26.txt` [OURS]:** columns RA, DEC, dis, name, ut_observation, prob, id.
  - 107,875 rows, 635 plates (XE region names), one time per plate.
  - By file contents and N we take this to be the **VV / "107,875" set** (an inference from matching counts; the papers' reported controls differ in detail) used in PASP 2025 (plate-based shadow test), Sci Rep 2025, and Doherty/Cann/Bruehl 2026.
  - 106,339 rows have DEC>0, the PASP hemispheric N. **This settles PASP's two sample sizes: 106,339 is the Dec>0 cut of 107,875.**
- **`prob` [V, VASCO-ML / 2605.01190 / 2609.05105]:** the ensemble classifier's probability that a candidate is a real transient rather than a plate defect. Basis: 250 labels, AUC 0.81.
- **Control sample `vanish-bruehl26-controlsample.txt` [OURS]:**
  - Columns RA, DEC, dis, name, ut_observation, in_earth_shadow, angular_dist_from_antisolar_deg, id.
  - 63,500 rows = exactly 100 per plate × 635. This matches the control of 2609.05105, not Doherty's 626×100 = 62,600 (that one is mirrored in `dca-doherty/VASCO-challenge` as `mc_control_sample.csv`).
  - in_earth_shadow=1 for **394 (0.620%)**. The flag is equivalent to angular distance <≈8.69° (the largest flagged value is 8.674°, the smallest unflagged 8.705°), close to the GEO umbra angle used by Watters (Doherty uses 8.50°). **Correction (after referee R1):** our later check (`src/check_control_flags.py`) reproduces all 394 flags exactly, with no extra ones, with a topocentric R_E cylinder at the control clock, not the umbra cone.
- **UT time definition [OURS; found earlier by others, see section 8]:** Correction (2026-12-14): we missed that Ryan P. Burke (GitHub `historical-plate-transient-analysis`, note dated 2026-08-20) and Justin Omps (Zenodo 10.5281/zenodo.23405425 and 10.5281/zenodo.23420179, October 2026) had already described the decimal-hour reading below, and also that the DSS date is, on most plates, the local date the night began rather than the UT date. The "not stated in any paper" claim here was wrong.
  - The DSS FITS header `DATE-OBS` for these plates has HH:MM fields with **MM ≥ 60 on 239/635 XE plates** (for example XE002 '1952-08-21T09:95:00'). That is impossible for sexagesimal time and expected (~40%) if HH.MM is **decimal hours**. The STScI SurveyPlateList shows the same pattern: 360 of 935 POSSI-E rows with numeric plate IDs (937 rows in all).
  - **`vanish-bruehl26` ut_observation = header read as decimal hours, on 635/635 plates.** For example XE614 header 06:47 → 06:28:12.
  - **The control sample's ut_observation = header read as sexagesimal HH:MM** (with overflow rolled into the hour, e.g. 09:95 → 10:35), on 635/635 plates.
  - The two files therefore disagree by 0.4×MM minutes per plate (0 to ~40 min). Any shadow comparison between transients and this control mixes two clocks.
  - Which reading is correct, and whether the time is exposure start or mid-exposure, is **not documented** in any paper or in the SVO pages.
  - The plate-list hour-angle column did not discriminate in our first quick check (residual scatter of ±1–2 h). **Superseded:** with OBSHA sign-flipped, the median |HA + OBSHA| is 3.50 min at the decoded time, 16.53 min at the raw reading and 21.28 min at mid-exposure (referee R1's computation), so the decoded time is probably exposure start. We still treat this as an assumption.
  - PASP 2025 treats the recorded time as exposure **start** (a 50-min window "starting from the recorded observation").
- **Exposure durations [OURS, DSS header EXPOSURE, 635 XE plates]:** 40 min (52 plates), 45 (290), 50 (260), 60 (30), 70 (3).
  - Papers assume a flat 50 min (PASP, Watters) or "45–50" / "40–60" min. None uses per-plate exposure.

## 7. Plate metadata used by each paper
| Paper | Metadata source | Exposure assumed | Time convention |
|---|---|---|---|
| Solano 2022 | DSS / EPOCH keyword | 45–60 min | not stated |
| PASP 2025 | STScI DSS Plate Server | ~50 min (45–50) | recorded time treated as start (window starts there) |
| Sci Rep 2025 | DSS Plate Finder | 50 min | dates only; UT vs local not stated |
| Watters 2026 | STScI SurveyPlateList.txt | 50 min | not stated |
| Doherty 2026a | catalog timestamps "UTC" | not stated | not stated |
| VASCO-ML / 2604.18799 | plates rebuilt by clustering | — | "observation date" |
| 2609.05105 | STScI XE list | ~50 min, 3000 s | not stated |

## Gaps none of these did
1. **A shadow null on a single clock.** No paper uses one documented time per plate (decimal vs sexagesimal DSS DATE-OBS, start vs mid) for both transients and control. The public SVO pair uses different conventions. Nobody propagates time uncertainty, or uses per-plate exposure (40–70 min), into the shadow geometry.
2. **Plate-matched random positions drawn from the real detection footprint.** Every control is uniform over a 6°×6° box (or a bounding box). None follows the observed radial and corner density profile (Watters: density rises toward edges), the vignetting, plate masks, or the empty strips. A per-plate null that keeps each plate's own transient spatial distribution was not run. For example, rotate or shift positions within the plate, or evaluate the shadow at the same plate-relative positions on other nights.
3. **Permutation nulls that keep plate scheduling.** Only Watters (normalising to 312 observing days) and Hayes (368 nights, coverage offset) condition on Palomar observing. Doherty's block permutations still shuffle calendar days. No one permutes nuclear-test dates among observing nights only, or shifts the test calendar by whole lunar cycles or years to keep seasonality and the dark-time schedule.
4. **Shadow test with plate as the unit.** Watters drew random plate sets (11 of 645). No one ran a hierarchical or per-plate likelihood that combines the shadowed-area fraction of each of the ~9–11 shadow-touching plates with that plate's own transient density, and its edge and corner structure, inside the shadow.
5. **Line-finding calibrated with defect injections.** PASP (Edmunds & George μ_r) and Doherty 2605.01190 (uniform bounding-box null) use analytic or uniform nulls. None injects realistic emulsion-defect populations (clustered, edge-enhanced, copy-plate holes) or runs the same finder on POSS-I blue plates, MAPS-only detections or the IR-matched WW set as a negative control. None corrects for the look-elsewhere effect over all boxes or plates.
6. **Same tests on a negative-control population.** No one ran the shadow and nuclear tests on catalogued stars, the WW IR-matched set, or low-`prob` deciles, using the identical pipeline and time convention.
7. **Pre-registration.** Only Cann's DASCH/MAPS artefact check is pre-registered (OSF). None of the shadow, nuclear or alignment claims has a pre-registered re-test with fixed sample, cuts, clock and null.
8. **Public code for the PASP shadow and Sci Rep analyses.** Neither has released code; data come on request. Doherty's replication repo URL is dead (404). VASCO-ML is the only end-to-end reproducible pipeline, and it uses dates rather than times for shadow membership.

## 8. Added 2026-12-14 (after release v1.0): DSS date convention, published before us
- **Burke, R. P.** (2026), GitHub `RyanPBurke/historical-plate-transient-analysis` (repository created 2026-08-18; note on the header date convention dated 2026-08-20, as cited by Omps). [S: dated note cited by Omps; repository checked to exist]
- **Omps, J.** (2026), "Corrected exposure times for the POSS-I plates in the VASCO transient archive, with a within-plate Earth-shadow test", Zenodo, v1.0 10.5281/zenodo.23405425 (2026-10-15), v1.1 10.5281/zenodo.23420179 (2026-10-16). [V: Zenodo record description]
  - The DSS headers give the UT time of day as decimal hours in the minutes field ("09:95" = 09:57) but, on most plates, the date the observing night began rather than the UT date.
  - The archive's `ut_observation` is one day early on 472 of 635 plates. Corrected times come from the 1960 Palomar plate log (VizieR VI/25), checked against its hour angles, the STScI plate-list Epoch column and known asteroids (31 of 31 at the corrected-date positions).
  - Within-plate Earth-shadow test on corrected dates: observed/expected 0.98 (plate-bootstrap 90% range 0.90 to 1.31); no altitude from 5,000 to 60,000 km shows a consistent deficit. Rerunning the VASCO-ML code on corrected dates leaves its ratio at 0.64, and a plate-by-plate expectation in its own geometry gives 0.91.
  - Code written by an AI assistant (Claude) at the author's direction; not peer reviewed; pre-registration osf.io/pa8v3.
- **Our check [OURS]:** VizieR VI/25 (downloaded 2026-12-14 from the CfA VizieR mirror; `data/raw/vizier_VI25/`) puts the plate start at PST + 8 h within 0.2 min of the decoded DSS time on 626 of 635 plates, and one day later than the DSS date on 473 of 635 by rounding (Omps counts 472 in the archive; we did not reconcile the difference). The header's own hour angle gives the same answer without VI/25: median |HA + OBSHA| 3.69 min on those plates at the DSS date, 0.42 min one day later. Our v1.0 release used the DSS dates and is corrected in v1.1 (FREEZE_AMENDMENTS A5).

