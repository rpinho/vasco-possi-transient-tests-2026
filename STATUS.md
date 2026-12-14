# STATUS — alien_vasco_1213
2026-12-13
- Data: SVO vanish-bruehl26 (107,875 transients, 635 plates), control sample (63,500), DSS headers (635), STScI
  SurveyPlateList (937 POSSI-E), nuclear list (176 tests). Prior art compiled (PRIOR_ART.md).
- FREEZE.md committed 4c23ad2 before the primary statistics. Amendments A1 (H2 C2a failed), A2 (H3 C3a failed),
  A3 (H3 inconclusive, before unsealing), A4 (deviations and R1 corrections).
- H1: controls pass; primary R1 = 0.995, exact p = 0.494 (not detected). Weighting and clock diagnostics post hoc.
  Spatial-cut variants recomputed on matched support (R1).
- H2 (regenerated after R1: unique offsets, span limit, XE001A/B, zero ratios, median split, S2b shift null):
  primary RR 1.084, shift p 0.64; S2b Fisher p 0.03 but shift p 0.19; C2a 0.73 (fail), C2b 0.037 (pass).
- H3: INCONCLUSIVE (A3: N-b null changes pair densities; C3a failed). Descriptive numbers only. C3b stopped unfinished (2.5 h on a loaded machine).
- Referee R1 (codex, clean room): REVISE with 4 FATAL wording/inference items; all addressed in this revision.
- Referee R2 (fresh clone): ACCEPT, no FATAL. Cheap non-fatal notes applied (wording, control conventions, finite H3
  power, sample-version wording, run_all, web captures dropped). Released.
- RELEASED 2026-12-13: https://github.com/rpinho/vasco-possi-transient-tests-2026 (commit 16cf43f, egress-gate PASS)
  and DOI 10.5281/zenodo.25160788 (concept 10.5281/zenodo.25160787; doi.org returns 200). Publications row added to
  rpinho/rpinho (149fe52). No X posts (lane rule).
- Open (non-fatal, R2): actual plate masks and orientation exchangeability for N1; exposure-integrated shadow; H3 needs a
  valid clustering-preserving null before any alignment claim; C3b/C3c not completed.
- 2026-12-14 v1.1 CORRECTION (orchestrator prior-art audit): DSS dates are the local night-start date, one day early on
  473/635 plates (Burke 2026, Omps 2026 first; verified here against VizieR VI/25 and the header hour angles). A5 rule
  fixed, everything date-dependent rerun (results/; v1.0 in results/v1.0_dss_dates/). Verdicts unchanged; the 25,000 km
  variant cluster and the calendar-day RR (1.37 -> 1.18) do not survive. Next: referee r3, README note, Zenodo v1.1.
- 2026-12-14 referee r3 (Claude clean room; Codex over usage limit until 12-18): ACCEPT, 8 non-fatal, all applied.
