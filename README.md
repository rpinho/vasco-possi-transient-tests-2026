# Do the 1950s Palomar plate transients avoid Earth's shadow, follow nuclear tests, or line up? Tests of three VASCO claims

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25160788.svg)](https://doi.org/10.5281/zenodo.25160788)

The question: do the POSS-I plate transients (the "vanishing stars" on 1949–1957 Palomar red plates) behave as the
VASCO papers claim?

We tested three claims on the public catalog of 107,875 transients on 635 plates (SVO archive `vanish-bruehl26`),
its control sample, the DSS plate headers and a public list of 176 nuclear tests. `FREEZE.md` fixed the tests, nulls
and thresholds before the primary statistics were computed. Deviations are listed in `FREEZE_AMENDMENTS.md` (A1–A4).

## What we found

**Earth's shadow: not detected under our frozen test.**
- At mid-exposure, with the umbra at 42,164 km, 423 transients fall in the shadow against 425.1 expected when each
  plate's own transients are turned and flipped on the plate. Ratio 0.995, p = 0.49.
- In controls, the test reached p < 0.05 on a planted population in which a third of the transients are sunlit
  glints 94.5% of the time.
- The test rests on about two effective plates. It cannot see a deficit in how many transients a plate has, only in
  where they sit on it.
- We reproduce the published 349 transients in shadow exactly. Expectations for that count depend on weighting:
  591 with every plate weighted equally (the published comparison is 610 of 114,300 random points, about 576
  expected), 399 with each plate weighted by its transient count (a 12.5% deficit). Plates have from 1 to 4,166
  transients. We found this after the freeze.
- Across 348 variants (altitude, shadow model, exposure clock, catalog cuts), 24 give p < 0.05 for a deficit, none at
  GEO. 23 of the 24 are at 25,000 km, near the altitude a 2026 VASCO paper fitted to this catalog. None passes a
  correction for the number of variants. We report it as an exploratory pattern.

**Nuclear tests: not detected on observing nights.**
- Over all calendar days we get the published pattern: RR = 1.37, Fisher p = 0.03 (published 1.45). "Palomar observed
  that day" alone gives RR = 1.35. Under a null that shifts the whole test calendar, both have p of about 0.2.
- Comparing observing nights only, transients per plate near tests vs other nights: RR = 1.08, p = 0.64 against
  2,894 shifted test calendars. Power against a 1.45 count boost was 72%.
- This does not show there is no association, or what causes the calendar-day pattern.

**Aligned groups: inconclusive.** The null we froze changes how close the transients sit to each other, so it cannot
test alignments. See `REPORT.md`.

**Not tested:** the link with UAP reports (UFOCAT is not public).

**A clock problem in the plate times.** The DSS `DATE-OBS` field stores decimal hours written as HH:MM ("09:95" is
09:57). The transient catalog decodes it; the control sample does not, so its times run 0–39 minutes late. With the
umbra at GEO, matched clocks give a 15.45% deficit (count-weighted), and mixing the two clocks raises it to 23.49%.

![Transients in shadow vs two expectations (post hoc)](results/fig1_shadow_expectations.png)

## What this is and isn't

- **It is not peer-reviewed.** An AI referee checked it in a clean room; its reports are in `referee/`.
- It does not say what the transients are. "Not detected under this test" is not proof that there is nothing.
- We did not look at the plates themselves or test the copy-plate defect explanation directly.
- The catalogs and the claims are the VASCO team's (Villarroel, Solano, Bruehl and coauthors). Watters et al. (2026),
  Hayes (2026) and Doherty (2026) critiqued or replicated parts of this before us, with other samples and methods.
  See `REPORT.md` and `PRIOR_ART.md`.

## Files

- `REPORT.md`: the full write-up. `PRIOR_ART.md`: what exists, with the published numbers.
- `FREEZE.md`: the plan. `FREEZE_AMENDMENTS.md`: A1 (H2 control failed), A2 (H3 control failed), A3 (H3 inconclusive),
  A4 (deviations and corrections after the referee).
- `src/`: code. `tests/`: unit and regression tests. `crosscheck/`: an independent reimplementation of the shadow count.
- `results/`: the computed numbers in the report (others come from the headers, the papers or the referee reports). `data/`: plate table, nuclear-test list; `data/raw/`: the public inputs.
- `referee/`: the AI referee reports. `run_all.sh`: reruns the analyses from `data/raw`.

## Credits

AI agents (Claude) did the analysis; I directed it. The referee was OpenAI Codex. Data: the SVO archive of vanishing
objects in POSS I red images (Spanish Virtual Observatory, CAB CSIC-INTA), the STScI Digitized Sky Survey, DOE/NV-209
and Wikipedia's nuclear-test series pages.

License: CC-BY-4.0 for our text and code; third-party data keep their own terms (see `LICENSE`).
