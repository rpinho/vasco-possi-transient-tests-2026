# Do the 1950s Palomar plate transients avoid Earth's shadow, follow nuclear tests, or line up? Tests of three VASCO claims

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25160787.svg)](https://doi.org/10.5281/zenodo.25160787)

All versions: 10.5281/zenodo.25160787. v1.1 (this version): [10.5281/zenodo.25210629](https://doi.org/10.5281/zenodo.25210629). v1.0: [10.5281/zenodo.25160788](https://doi.org/10.5281/zenodo.25160788).

> **Correction (v1.1, 2026-12-14).** Version 1.0 used the plate dates as the DSS headers give them. On most plates
> that is the local date the night began, not the UT date, so our dates were one day early on 473 of 635 plates. Ryan
> P. Burke (GitHub, August 2026) and Justin Omps (Zenodo
> [10.5281/zenodo.23405425](https://doi.org/10.5281/zenodo.23405425), October 2026) published this, and the
> decimal-hour reading of the times, before us. We missed both and presented the decoding as ours. We checked the
> dates against the 1960 Palomar plate catalogue (VizieR VI/25) and the headers' own hour angles, and reran
> everything that depends on dates (`FREEZE_AMENDMENTS.md` A5). The numbers below are the corrected ones. What changed:
> the shadow test is still not detected (R1 0.92, p = 0.28, was 0.995, p = 0.49); the 25,000 km pattern in the
> shadow variants is gone (4 of 348 cells at p < 0.05, was 24); the nuclear-test test on observing nights is still
> not detected (RR 1.07, p = 0.69); and our reconstruction of the published calendar-day association falls from RR 1.37
> (Fisher p = 0.03) to 1.18 (p = 0.28). Version 1.0 results are kept in `results/v1.0_dss_dates/`.

The question: do the POSS-I plate transients (the "vanishing stars" on 1949–1957 Palomar red plates) behave as the
VASCO papers claim?

We tested three claims on the public catalog of 107,875 transients on 635 plates (SVO archive `vanish-bruehl26`),
its control sample, the DSS plate headers and a public list of 176 nuclear tests. `FREEZE.md` fixed the tests, nulls
and thresholds before the primary statistics were computed. Deviations are listed in `FREEZE_AMENDMENTS.md` (A1–A5).

## What we found

**Earth's shadow: not detected under our frozen test.**
- At mid-exposure, with the umbra at 42,164 km, 307 transients fall in the shadow against 333.4 expected when each
  plate's own transients are turned and flipped on the plate. Ratio 0.92, p = 0.28.
- In controls, the test reached p < 0.05 on a planted population in which a third of the transients are sunlit
  glints 97% of the time.
- The test rests on about one effective plate (XE415 carries 92% of the null variance). It cannot see a deficit in how
  many transients a plate has, only in where they sit on it.
- At the DSS dates we reproduce the published 349 transients in shadow exactly. At the corrected dates the same
  geometry gives 286. Expectations depend on weighting: 493 with every plate weighted equally, 336 with each plate
  weighted by its transient count (a 14.9% deficit; 399 and 12.5% at the DSS dates). Plates have from 1 to 4,166
  transients. We found this after the freeze.
- Across 348 variants (altitude, shadow model, exposure clock, catalog cuts), 4 give p < 0.05 for a deficit (smallest
  p = 0.016), none at GEO. At the DSS dates it was 24, 23 of them at 25,000 km; that pattern does not survive the
  date correction.

**Nuclear tests: not detected on observing nights.**
- Comparing observing nights only, transients per plate near tests vs other nights: RR = 1.07, p = 0.69 against
  2,894 shifted test calendars. Power against a 1.45 count boost was 71%.
- Over all calendar days, at the DSS dates we got the published pattern: RR = 1.37, Fisher p = 0.03 (published 1.45).
  With the plate dates in UT, as the test dates are, it is RR = 1.18, Fisher p = 0.28, and "Palomar observed that
  day" alone gives RR = 1.17.
- This does not show there is no association.

**Aligned groups: inconclusive.** The null we froze changes how close the transients sit to each other, so it cannot
test alignments. See `REPORT.md`.

**Not tested:** the link with UAP reports (UFOCAT is not public).

**Plate times.** The DSS `DATE-OBS` field stores decimal hours written as HH:MM ("09:95" is 09:57), and on most
plates the local date the night began (Burke 2026; Omps 2026). The transient catalog decodes the hours but keeps the
date; the control sample decodes neither, so its times also run 0–39 minutes late. With the umbra at GEO and UT
dates, matched clocks give a 16.2% deficit (count-weighted), and mixing the two clocks raises it to 20.9%.

![Transients in shadow vs two expectations (post hoc)](results/fig1_shadow_expectations.png)

## What this is and isn't

- **It is not peer-reviewed.** AI referees checked it in a clean room; their reports are in `referee/`.
- It does not say what the transients are. "Not detected under this test" is not proof that there is nothing.
- We did not look at the plates themselves or test the copy-plate defect explanation directly.
- The catalogs and the claims are the VASCO team's (Villarroel, Solano, Bruehl and coauthors). Watters et al. (2026),
  Hayes (2026) and Doherty (2026) critiqued or replicated parts of this before us, with other samples and methods.
  Burke (2026) and Omps (2026) found the plate-time convention first, and Omps ran a within-plate shadow test on
  corrected dates before us (ratio 0.98).
  See `REPORT.md` and `PRIOR_ART.md`.

## Files

- `REPORT.md`: the full write-up. `PRIOR_ART.md`: what exists, with the published numbers.
- `FREEZE.md`: the plan. `FREEZE_AMENDMENTS.md`: A1 (H2 control failed), A2 (H3 control failed), A3 (H3 inconclusive),
  A4 (deviations and corrections after the referee), A5 (plate dates corrected to UT, v1.1).
- `src/`: code. `tests/`: unit and regression tests. `crosscheck/`: an independent reimplementation of the shadow count.
- `results/`: the computed numbers in the report (others come from the headers, the papers or the referee reports). `data/`: plate table, nuclear-test list; `data/raw/`: the public inputs.
- `referee/`: the AI referee reports. `run_all.sh`: reruns the analyses from `data/raw`.

## Credits

AI agents (Claude) did the analysis; I directed it. The referee was OpenAI Codex for version 1.0 and Claude in a clean
room for the v1.1 correction (Codex was over its usage limit). Data: the SVO archive of vanishing
objects in POSS I red images (Spanish Virtual Observatory, CAB CSIC-INTA), the STScI Digitized Sky Survey, the 1960
Palomar plate catalogue (VizieR VI/25, CDS), DOE/NV-209 and Wikipedia's nuclear-test series pages. The plate-date
correction is Ryan P. Burke's and Justin Omps's.

License: CC-BY-4.0 for our text and code; third-party data keep their own terms (see `LICENSE`).
