#!/bin/bash
# Rerun every analysis from the archived public inputs in data/raw (no network needed except optional refetch).
# Optional refetch: python3 src/fetch_plate_headers.py (DSS headers), the SVO cone dumps (see data/raw/SHA256SUMS),
# and src/build_nuclear_list.py (Wikipedia + DOE/NV-209).
set -e
mkdir -p logs results/sealed
# The nuclear-test list is rebuilt with: python3 -I src/fetch_nuclear_sources.py; $PY src/build_nuclear_list.py (not run
# here; tested 2026-12-13: with fresh downloads the build reproduced data/nuclear_tests_1949_1957.csv byte for byte).
PY=".venv/bin/python -I"
$PY -m pytest -q tests
$PY src/build_plates.py
$PY src/check_dates_vi25.py > logs/check_dates_vi25.log   # A5 cross-check against VizieR VI/25
$PY src/check_control_flags.py > logs/check_control_flags.log
$PY src/h1_shadow.py controls
$PY src/h1_shadow.py primary
$PY src/h1_shadow.py variants
$PY src/h1_shadow.py spatial         # R1: spatial cuts with N2/N3 on the same support
$PY src/diag_weighting.py          # post hoc (UT dates)
VASCO_DATES=dss $PY src/diag_weighting.py   # v1.1: the published 349 at the DSS dates -> results/diag_weighting_dss.json
$PY src/robust_h1.py               # post hoc
$PY src/h2_nuclear.py controls
$PY src/h2_nuclear.py controls_1000
$PY src/h2_nuclear.py power
$PY src/h2_nuclear.py primary
$PY src/h2_nuclear.py variants
$PY src/h2_nuclear.py within2
$PY src/h3_align.py controls
$PY src/h3_power.py
$PY src/h3_align.py primary_sealed   # unsealed after FREEZE_AMENDMENTS A3
cp results/sealed/h3_primary.json results/h3_primary.json
# H3 variants were stopped once A3 declared the H3 null invalid (see REPORT.md)
$PY src/h3_perplate.py           # descriptive, after A3
$PY crosscheck/shadow_xc.py > logs/crosscheck.log   # writes crosscheck/RESULTS_rerun.md
$PY src/figures.py
$PY src/summarize_v11.py         # v1.0 vs v1.1 comparison (needs results/v1.0_dss_dates/)
# v1.0 behaviour (DSS dates) for any step: prefix VASCO_DATES=dss
