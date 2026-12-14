# LAUNCH_FACTS — alien_vasco_1213 (VASCO POSS-I transient claims)

Facts any announcement may use. Nothing else. Lane rule: nothing posted on X from this lane.

- Repo: https://github.com/rpinho/vasco-possi-transient-tests-2026
- DOI: v1.1 10.5281/zenodo.25210629; v1.0 10.5281/zenodo.25160788; all versions 10.5281/zenodo.25160787
- What: tests of three VASCO claims about 1949–1957 POSS-I plate transients, on the public SVO catalog (107,875
  transients, 635 plates), with a written plan (FREEZE.md) and listed deviations (A1–A5).
- Version 1.1 (2026-12-14) corrects the plate dates to UT: v1.0 used the DSS header dates, one day early on 473 of 635
  plates. Ryan P. Burke (GitHub, Aug 2026) and Justin Omps (Zenodo 10.5281/zenodo.23405425, Oct 2026) published the
  date convention and the decimal-hour reading first; v1.0 missed them.
- Earth shadow: not detected under the frozen within-plate symmetry test: 307 in the GEO umbra at mid-exposure vs
  333.4 expected, exact p = 0.28 (v1.0: 423 vs 425.1, p = 0.49). The test rests on about one effective plate.
- The published 349 in shadow is reproduced at the DSS dates; at UT dates the same geometry gives 286. Count-weighted
  expectation 336 (14.9% deficit), equal-plate 493. Found after the freeze.
- Clock: DSS DATE-OBS stores decimal hours as HH:MM and, on most plates, the local night-start date; the SVO control
  sample also uses the undecoded clock (0–39 min late).
- Variants: 4 of 348 give p < 0.05 for a deficit, none at GEO, none passes Bonferroni. The v1.0 cluster at 25,000 km
  (23 cells) does not survive the date correction.
- Nuclear tests: not detected on observing nights (RR 1.07, shift p = 0.69). Calendar-day RR at UT plate dates 1.18
  (Fisher p = 0.28); at the DSS dates it was 1.37 (p = 0.03).
- Alignments: inconclusive (the frozen null failed its own check).
- UAP-report correlation: not tested.
- Review: blind AI referee, clean room: OpenAI Codex, two rounds on v1.0 (round 2 ACCEPT); Claude for the v1.1
  correction (round 3 ACCEPT, same model family as the analysis agents). Not peer-reviewed.
- Made by: AI agents (Claude) did the analysis; Ricardo directed it.
- Credit: the VASCO team (Villarroel, Solano, Bruehl and coauthors) for the catalogs and claims; Watters et al. 2026,
  Hayes 2026, Doherty 2026 for earlier critiques and replications; Burke 2026 and Omps 2026 for the plate-date
  correction and the first corrected-date within-plate shadow test (Omps, ratio 0.98).

Never say: "debunked", "confirmed", "ruled out", "no association", "plate defects proven", "aliens".
