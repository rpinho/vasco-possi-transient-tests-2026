# Fresh-clone reproducibility check

Date: 2026-12-13
Source: `<repo>/` (not modified)
Clone: `<repo>/
Commit: `e6322fb09f0a9733f27d010e47ffeccb30aedd78` ("report: per-plate H1 detail")

Environment: `uv venv` with Python 3.14.9; astropy 8.0.3, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, matplotlib 3.11.2 (all pinned), pytest 9.2.0 (unpinned in requirements.txt). Every script ran as `.venv/bin/python -I`.

## Steps and exit codes

| step | result | wall time |
|---|---|---|
| `pytest -q tests` | 8 passed, exit 0 | 13 s |
| `src/build_plates.py` | exit 0, 635 plates; `git diff --stat data/plates.csv` empty | |
| `src/h1_shadow.py primary` | exit 0 | 33 s |
| `src/h2_nuclear.py primary` | exit 0 | 21 s |
| `src/h2_nuclear.py controls` | exit 0 | 19 s |
| `src/diag_weighting.py` | exit 0 | 110 s |
| `src/check_control_flags.py` | exit 0 | 158 s |

The only warning was one astropy IERS polar-motion warning in build_plates (dates before IERS coverage, so it falls back to the 50-year mean). It had no effect: plates.csv came out byte-identical.

After all runs, `git status` was clean apart from the gitignored .venv and caches. `git diff --stat results/ logs/` was empty.

## Key numbers (committed vs. fresh clone)

| file | key | committed | fresh clone | identical |
|---|---|---|---|---|
| h1_primary.json | O | 423 | 423 | yes |
| h1_primary.json | null_mean | 425.1095 | 425.1095 | yes |
| h1_primary.json | R1 | 0.9950377490975854 | 0.9950377490975854 | yes |
| h1_primary.json | p1_deficit | 0.49627518624068795 | 0.49627518624068795 | yes |
| h1_primary.json | R2 | 1.0157607405592184 | 1.0157607405592184 | yes |
| h1_primary.json | R3 | 1.0007097232079487 | 1.0007097232079487 | yes |
| h2_primary.json | S2a_primary.RR | 1.079993209284169 | 1.079993209284169 | yes |
| h2_primary.json | S2a_primary.p_shift | 0.6609116022099447 | 0.6609116022099447 | yes |
| h2_primary.json | S2b_replication.RR_any | 1.3689382990550307 | 1.3689382990550307 | yes |
| h2_primary.json | S2b_replication.fisher_p | 0.03046296434191353 | 0.03046296434191353 | yes |
| h2_primary.json | S2b_replication.RR_observing_schedule_alone | 1.3531428571428572 | 1.3531428571428572 | yes |
| h2_controls.json | C2a_detection_rate | 0.785 | 0.785 | yes |
| h2_controls.json | C2a_mean_RR | 1.4682304255587426 | 1.4682304255587426 | yes |
| h2_controls.json | C2b_fp_rate | 0.0425 | 0.0425 | yes |
| h2_controls.json | pass_C2a | False | False | yes |
| h2_controls.json | pass_C2b | True | True | yes |
| diag_weighting.json | start/cylinder.O | 349 | 349 | yes |
| diag_weighting.json | start/cylinder.E_weighted | 398.75 | 398.75 | yes |
| diag_weighting.json | start/cylinder.E_unweighted | 591.1889763779527 | 591.1889763779527 | yes |

I also compared every leaf of h1_primary.json, h2_primary.json, h2_controls.json and diag_weighting.json, including per-plate detail and null quantiles, against `git show HEAD:`. There were 0 differing leaves in all four files, so the seeded randomness reproduces exactly.

## One finding: logs/check_control_flags.log is incomplete

check_control_flags.py prints to stdout and writes no files, so I compared its stdout with the two committed logs:
- Every agreement line matches `logs/check_control_flags.log` exactly.
- Every `confusion` line matches `logs/check_control_flags_confusion.log` exactly (9 lines).
- `logs/check_control_flags.log` is missing the three `cylinder` confusion lines that the current script prints. Its other confusion lines match.
  - `confusion ctrl_listed cylinder both 394 ours_only 0 theirs_only 0`
  - `confusion start cylinder both 348 ours_only 0 theirs_only 46`
  - `confusion mid cylinder both 386 ours_only 9 theirs_only 8`

Most likely `check_control_flags.log` was captured before the cylinder mode was added. No number in it is different, but it is not a full transcript of the current script. Options: regenerate it, or note that the `_confusion` log is the complete one.

## Minor

- `pytest` is unpinned in requirements.txt. It doesn't affect results, but pinning it would make the environment fully specified.
