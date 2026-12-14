# Referee report, round 3 (final): the v1.1 plate-date correction

Scope: commits 238d1d5 (A5 text, v1.0 results archived) and 91e3283 (rule code, rerun, text), checked in a clean
room. I read README, REPORT, FREEZE_AMENDMENTS (A5), PRIOR_ART §8, LAUNCH_FACTS, CITATION, STATUS, src/datefix.py,
check_dates_vi25.py, build_plates.py, h1_shadow.py, h2_nuclear.py, diag_weighting.py, summarize_v11.py, figures.py,
tests/, results/ and results/v1.0_dss_dates/. My scripts and logs are in `_referee_audit/` (see its README). All 16
tests pass.

**Referee identity, stated for the record.** This round-3 report was written by an Anthropic Claude model (Claude
Opus 5.5) acting as the referee. It was not OpenAI Codex. The analysis agents were also Claude models, so this
round's referee shares a model family with the authors' agents. See (e).

## 1. Executive assessment

The correction is right, it was applied consistently, and the reported numbers are accurate. I reproduced the date
convention from the raw inputs with three sources: the DSS header hour angles, VizieR VI/25, and a third source the
bundle does not use, the STScI plate-list `Epoch` column. On that column the corrected dates are closer on 433 of
478 shifted plates, and the median |Epoch − date| falls from 0.94 d to 0.10 d. My reimplementation of rule A5 gives
the bundle's day shift on all 635 plates. On a copy of `src/`, the H1 and H2 primaries came out byte-identical to
`results/`. Every v1.0 and v1.1 number I checked in README, REPORT and LAUNCH_FACTS matches the result files. The
verdicts hold when the disputed plates are dated from VI/25 instead.

The amendment text has some factual errors, and some disclosures are missing or misdiagnosed:
- Two statements about VI/25 are wrong: "0.2 min on every plate" and "17 plates by one day".
- XE217 is misdiagnosed. Its DSS header is a verbatim copy of XE001A's record.
- The −1 day shifts are contradicted by the other date sources.
- About 13 plates have hour-angle residuals too large to choose a date, and this is not disclosed.
- The A5 addendum and the rule code are dated only by the results commit.
- One diagnostic row still mixes the two date conventions.
- Local paths appear in tracked logs.
- The bundle names the wrong round-3 referee.

None of these changes a verdict or a headline number, so none is FATAL.

## 2. Audit

### (a) Is the date claim right, and is the A5 rule sound?

**Main claim: confirmed.** I rebuilt the times from the raw headers (decoded DATE-OBS, OBSHA, PLTRA/PLTDEC as
J2000) and computed |HA + OBSHA| at d = −1, 0, +1 (`a_dates.log`):
- Median |R| over all 635 plates is 3.50 min at the DSS date. This is v1.0's "3.50 min" figure.
- On VI/25's 473 "+1" plates, the median falls from 3.69 min to 0.42 min one day later. On the other plates it is
  0.41 min at the DSS date. This matches A5's 3.69 / 0.42 / 0.40.
- The argmin rule gives −1: 4, 0: 154, +1: 477. XE217 then falls back from −1 to +1, which gives the bundle's
  478 / 154 / 3. Agreement with `data/plates.csv` `day_shift` is 635 of 635.
- Using PLATERA (the J2000 field centre) instead of the plate centre gives a worse median residual (0.57 min) and
  9 different shifts. Reading PLTRA as B1950 is clearly wrong (1.97 min). The bundle's choice is the best of the three.

VI/25 day offsets by year match REPORT ("1953, when 145 of 146 plates already carry the UT date"). Two related
statements need fixing:
- A5 says the DSS date is early "in all years except 1953". In VI/25, 1949 is 5 of 6 at offset 0, 1954 has 6 at 0
  and 1957 has 2 of 4 at 0.
- The plate-list `Epoch` column (`d_epoch.log`) independently backs the bulk correction (see §1).

**Errors and gaps in how the disagreements and fallbacks are described:**
1. **"Matches VI/25 + 8 h to 0.2 min on every plate"** (A5, REPORT, PRIOR_ART) is false. The bundle's own
   `results/date_check_VI25.csv` shows 9 plates off by whole hours or more:
   - XE098 and XE498: −4 h.
   - XE176 and XE484: +1 h.
   - XE274, XE342 and XE400: −1 h.
   - XE389: −24 min.
   - XE217: a different night.

   Four of these (20 h, 23 h, 23 h, 25 h) are counted among the "473 one day early" by rounding.
2. **"Header rule and VI/25 disagree on 17 plates by one day"** is wrong in detail. Of the 17:
   - 12 differ by one day: XE010, 255, 321, 389, 464, 468, 471, 472, 541, 562, 574, 636.
   - 2 differ by two days: XE584 and XE587 (rule −1, VI/25 +1).
   - 3 are gross VI/25 mismatches: XE217 (−829 d), XE498 (+62 d) and XE603 (+365 d).
3. **The −1 shifts.** A −1 shift means the DSS date is later than the UT date. That contradicts the convention A5
   itself describes (DSS date = local date the night began, which is never after the UT date). On all three −1 plates,
   VI/25 and Epoch both disagree with the rule:
   - XE255: Epoch and VI/25 say 0.
   - XE584 and XE587: Epoch and VI/25 say +1, so the rule may be 2 days off.
   - On XE584 the header residuals at −1 and 0 are −2.0 and +2.0 min, an exact tie.

   Allowing d = −1 is defensible as a pre-set rule, but it should be disclosed as the rule's weak point.
4. **Undiscriminating residuals.** 13 plates keep a residual larger than half the daily drift (1.97 min) at the chosen
   shift, and 11 keep one larger than a full day's drift (4 min). Examples: XE284 13.7, XE543 12.4, XE509 12.0, XE055 9.1,
   XE541 8.3, XE574 7.6 min. On these plates the header hour angle cannot pick the date. The rule still picks one,
   +1 in every case. The 30-min fallback threshold is far looser than the 3.94 min/day signal. On XE541 and XE574 the
   header-chosen +1 is contradicted by VI/25. A5 reports only medians and the two > 30 min cases.
5. **XE217 is misdiagnosed.** A5 says its "VI/25 match is a different night". The evidence says its *header* is wrong.
   Its DATE-OBS (1952-08-22T05:53), hour angle (−0.1333 h), zenith distance (56.44374°) and airmass (1.804907) are
   identical to XE001A's plate-list record. A 56° zenith distance is impossible for a δ = +41° field near the meridian.
   VI/25 (1950-05-15 21:03 PST, own-HA residual 0.3 min) and the Epoch column (1950.370) agree on 1950-05-16 05:03 UT.
   The fallback (+1 day) therefore leaves XE217 (174 transients) about 2.3 years off. The same error was present in
   v1.0 and in the published catalogue's timestamps. There are also larger Epoch-vs-DSS conflicts (XE128 −730 d,
   XE098, XE102, XE431, XE570 about ±1–2 months). These are probably transcription errors in one source, but they are
   worth a sentence.
6. **XE389 fallback.** The DATE-OBS is malformed. VI/25 (own-HA residual 0.8 min) and Epoch both give offset 0, while
   the fallback gives +1.
7. **Plates with no DSS header (H2 only, `e_noheader.log`).** XE001B gets −1 with a 22.9-min residual. That residual is
   meaningless at δ = 89.8°, but it is under the 30-min threshold so the result is used. Both XE001A/B have zero
   transients, so the effect is negligible, but this is not stated.
8. **Pre-registration evidence.** Commit 238d1d5 holds only the A5 text. `src/datefix.py`, `check_dates_vi25.py`, the
   `day_shift` column, the XE217/XE389 fallback and the "A5 addendum" first appear in 91e3283, together with all the
   corrected results. "Same day, before any corrected statistic" is therefore author-reported, like the A2 sealing.
   It should be labelled the same way.

**Sensitivity (mine).** I changed 14 plates to the VI/25 day offset: the 13 clean-match disagreements plus XE389 → 0.
I also moved XE217 to its VI/25 date in H1.
- H1: 307 vs 335.7, R1 = 0.914, exact p = 0.243. Reported: 307 vs 333.4, 0.921, 0.278.
- H2: RR 1.069, shift p = 0.70.
- Calendar-day RR: 1.15, Fisher p = 0.37.
- XE217 at its true date does not enter the GEO screen.

The verdicts do not depend on the disputed plates.

### (b) Is the correction applied correctly and consistently?

- **H1.** `load()` takes all clocks (start, mid, end) from `t_utc`. The control-sample clock gets the same `day_shift`,
  and its 0–39 min offset is kept, as REPORT says. The transient-catalogue timestamps are not used. Controls, primary,
  variants, spatial rows, robustness and diag_weighting all call `load()` and were rerun. `h1_variants_within2` uses
  the H1 frames. H3 uses positions only and is unaffected.
- **H2.** `load_plates()` applies the header `day_shift` and runs the same rule on plate-list hour angles for the 9
  plates without a header. The plate-list HA has the same sign as OBSHA (XE002: −0.0833 in both). The span moves to
  1949-11-20..1957-12-20, which I confirmed from the corrected dates. Windows, shift offsets, the calendar replication
  (now 2,717 days) and Fig. 2 all use the corrected dates.
- **Dates still used uncorrected:**
  - `diag_weighting.py`, row `ctrl/cylinder`, takes its expectation from the archive's published `in_earth_shadow` flags
    (DSS dates), but its observed count from the shifted clock. Its E values (669.33 / 453.67) are identical in
    `diag_weighting.json` and `diag_weighting_dss.json`. The row is in `results/diag_weighting.json` and
    `v11_summary.json` but is not quoted in the text. Label it or drop it in UT mode.
  - `check_control_flags.py` correctly stays at DSS dates (it reproduces the archive's flags). Say so in one line.
  - `crosscheck/` was not rerun, and the bundle discloses this.
- `logs/check_dates_vi25.log` is written by `run_all.sh` but is not committed (minor).

### (c) Do the numbers match? (`c_numbers.log`; primaries rerun byte-identical, `rerun/`)

All quoted values match the result files:
- H1 primary, v1.1: 307 / 333.37 / 0.921 / exact p 0.278. Null range 0.806–1.066. R2 0.934, R3 0.844.
- H1 primary, v1.0: 423 / 425.11 / 0.995 / 0.494. Null range 0.887–1.119. R2 1.016, R3 1.001.
- Plates screened / with shadowed area / changing: 10 / 6 / 5 (v1.1); 12 / 9 / 7 (v1.0).
- Effective plates: 1.17 with XE415 at 92.4% (v1.1); 2.01 with XE415 at 68% (v1.0).
- Leave-one-out R1: 0.875 (without XE422) to 1.007 (without XE415).
- C1a at g = 0.33: 97% / 94.5%. C1b: 5.5% / 6.25%.
- H1 variants, v1.1: 4 of 348 cells, 2 at 8,629 km and 2 at 18,629 km, all with the end clock and no catalogue cut.
  R1 0.92–0.98, minimum p 0.0165. At GEO: 0 of 120 significant, R1 0.824–1.003.
- H1 variants, v1.0: 24 cells, 23 of them at 25,000 km, minimum p 0.0045. At GEO, R1 0.811–1.057.
- H2 primary, v1.1: 644 plates, 320 nights, RR 1.071, p 0.69 (lunar 0.73, year 0.73, block 0.44). 47 nights / 96 plates
  in window. RR_any 1.01 (p 0.64), median split 1.00 (p 0.99).
- H2 controls, v1.1: false-positive rate 0.052, power at 1.45 0.718. Power curve 0.184 / 0.713 / 0.972.
- H2 variants, v1.1: 29 of 492 significant, minimum p 0.010. The quoted subset ranges (Pacific 2.1–13.9, UK 0–0.16,
  USSR 0.55–0.84, four US/Nevada cells 1.17–1.92, three of them within 2°) are right.
- H2 variants, v1.0: 21 of 492, minimum p 0.020.
- Calendar-day replication, v1.1: 47 of 350 vs 269 of 2,367 days, RR 1.18, Fisher p 0.28, shift-null p 0.47. Schedule
  alone: 1.17 (p 0.29). Day after a test: 1.11 vs 1.09.
- Calendar-day replication, v1.0: RR 1.37, p 0.03.
- Diagnostics: 286 / 492.7 / 336.1 (14.9% deficit). Clock mismatch: 264 vs 314.87 (16.2%) and 333.86 (20.9%). At DSS
  dates: 349 / 591.2 / 398.75.
- Fig. 1 and Fig. 2 show the v1.1 values.

One cosmetic point: the v1.1 variant cell with p = 0.049975 (2,000 draws) counts as p < 0.05. Fine as stated.

### (d) Is it clear which numbers are v1.0 and which are v1.1? Any wrong or overclaimed statements?

The labelling is mostly good: the Status block, the "Correction (v1.1)" table, the "(v1.0 text)" tags and the
statement that the H1 and H2 sections are v1.0. Issues:
- **Stale v1.0 numbers outside the labelled sections.** REPORT "What these tests could and could not see" still says
  94.5%, "about two effective plates", 72% and 98%. At v1.1 these are 97%, about 1.2 effective plates, 71% and 97%.
  "About two" is now wrong in the anti-conservative direction: the test rests on one plate.
- **Calendar-day change.** The text handles it properly. It says UT plate dates are the matched pairing with UTC test
  dates, that the schedule alone gives RR 1.17, and it explicitly does not claim the published number came from the date
  error. No overclaim either way.
- **The disappearing 25,000 km pattern.** "Does not survive the date correction" is accurate. It would help to add that
  the 4 new cells are equally exploratory and that the v1.0 cluster was an artefact of misdated geometry, not evidence
  for or against an altitude. The current wording is acceptable.
- **H1 v1.1 R1 = 0.92.** This is lower than v1.0's but not significant. The text does not over-read it. It rightly
  stresses that XE415 alone carries 92% of the null variance, and that dropping XE415 gives 1.007.
- **The A5 statements in (a)1, 2 and 5** are factual errors in the amendment record and need correcting.

### (e) Release hygiene

- **Local paths.** Tracked `logs/v1.1/h1_controls.log` (new in v1.1) contains the absolute local checkout path. Tracked
  `logs/h3_controls.log` (from v1.0) contains a home directory with a username. `make_release.sh` copies all tracked
  files, so both would be published. No secrets or personal data beyond the author's own public name, ORCID and
  noreply address.
- **AI-involvement statement.** REPORT says "A blind AI referee (OpenAI Codex …) … reviewed the v1.1 date correction in
  a third round". LAUNCH_FACTS says the same, and README says "The referee was OpenAI Codex". These are not true for
  this round: this review was done by a Claude model (Anthropic), the same family as the analysis agents. The text also
  asserts the third round before the report exists in `referee/`. State the reviewer of each round accurately, note
  the shared model family for round 3, and add this report to `referee/`.
- **Credit.** Burke and Omps are credited plainly and consistently in README, REPORT, PRIOR_ART §8, LAUNCH_FACTS and
  A5, including the admission that v1.0 "presented the decoding as ours". Two small points:
  - Omps reports 472 plates one day early; the bundle says 473. One clause reconciling the two would help.
  - REPORT "Our additions" claims "the count-weighted expectation at matched clocks". Omps's "plate-by-plate expectation
    in its own geometry gives 0.91" is close to a count-weighted expectation and should be acknowledged there.
- **Forbidden words.** No "debunked" or "confirmed" in the claim text. "Confirmed" appears only in a quoted VASCO
  selection criterion in PRIOR_ART.
- **CITATION.cff.** Version "1.1", but the DOI is the v1.0 version DOI. Use the concept DOI (…25160787) or the new v1.1
  DOI.

## 3. Required fixes

1. NON-FATAL — Correct A5, REPORT and PRIOR_ART on VI/25:
   - The time-of-day match holds for 626 of 635 plates, not "every plate". List the 9 exceptions.
   - The 17 disagreements are 12 one-day, 2 two-day and 3 gross. Give that breakdown.
   - The DSS date is not early "in all years except 1953": 1949 is mostly 0 in VI/25.
2. NON-FATAL — Re-describe XE217. Its header is a copy of XE001A's record, and VI/25 plus Epoch put it on
   1950-05-16 05:03 UT. Then either date it from VI/25 or state that it stays about 2.3 years off (it is outside the
   GEO screen, so H1 is unaffected). Also mention the XE389 conflict (VI/25 and Epoch say 0, the fallback says +1).
3. NON-FATAL — Disclose the rule's weak points:
   - The 3 −1 shifts contradict the stated convention and both other sources.
   - 13 plates have residuals above half the daily drift.
   - The 30-min threshold is loose.
   - XE001B gets −1 at 22.9 min.

   Report the VI/25-substitution sensitivity: H1 R1 0.914, p 0.24; H2 RR 1.07, p 0.70; calendar-day RR 1.15, p 0.37.
4. NON-FATAL — Mark the A5 addendum and the rule code as committed with the results (91e3283), so "before any corrected
   statistic" is author-reported.
5. NON-FATAL — Label or remove the `ctrl/cylinder` row in UT mode in `diag_weighting.json`, because it mixes DSS-date
   flags with UT-date counts. Add a note that `check_control_flags.py` deliberately stays at DSS dates.
6. NON-FATAL — Update REPORT "What these tests could and could not see" to the v1.1 values, or label it v1.0.
7. NON-FATAL — Release hygiene and provenance:
   - Scrub the local paths from `logs/v1.1/h1_controls.log` and `logs/h3_controls.log`.
   - State the round-3 referee truthfully (a Claude model, same family as the analysis agents, not OpenAI Codex) in
     README, REPORT and LAUNCH_FACTS, and add this report to `referee/`.
   - Fix the DOI in CITATION.cff.
   - Commit `logs/check_dates_vi25.log`.
8. NON-FATAL — Reconcile 473 vs Omps's 472, and acknowledge Omps's plate-by-plate expectation next to the
   "count-weighted expectation" novelty claim.

No FATAL items. The date correction is right for the bulk of the plates and is applied consistently. Its numbers are
reproduced exactly. The verdicts (H1 not detected, H2 not detected, H3 inconclusive) and the two changes highlighted
(the 25,000 km cluster disappears; the calendar-day RR falls from 1.37 to 1.18) hold under every alternative dating I
tried.

VERDICT: ACCEPT
