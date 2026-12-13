# Independent shadow cross-check (r = 42,164 km, Palomar topocentric LOS)
Sun: astropy get_body("sun") builtin ephemeris, GCRS geocentric; observer via EarthLocation.get_gcrs. RA/Dec taken as GCRS directions.
Transients 107875, plates with transients 635, control plates 635, controls without transient-plate time: 0

## 1. Totals
| combo | O | E_w | O/E_w | E_unw | O/E_unw |
|---|---|---|---|---|---|
| start/cyl | 349 | 398.75 | 0.875 | 591.19 | 0.590 |
| start/umb | 322 | 380.83 | 0.846 | 560.61 | 0.574 |
| mid/cyl | 466 | 470.37 | 0.991 | 671.03 | 0.694 |
| mid/umb | 423 | 422.70 | 1.001 | 621.77 | 0.680 |

## 2. Per plate, start/cyl (7 plates)
| plate | n_p | ctrl frac | O_p |
|---|---|---|---|
| XE356 | 102 | 0.03 | 15 |
| XE369 | 94 | 0.52 | 50 |
| XE415 | 336 | 0.62 | 149 |
| XE422 | 122 | 1.00 | 122 |
| XE472 | 13 | 0.77 | 6 |
| XE475 | 473 | 0.00 | 4 |
| XE532 | 12 | 0.54 | 3 |

## 2. Per plate, mid/umb (8 plates)
| plate | n_p | ctrl frac | O_p |
|---|---|---|---|
| XE356 | 102 | 0.07 | 33 |
| XE369 | 94 | 0.48 | 45 |
| XE413 | 158 | 0.08 | 16 |
| XE415 | 336 | 0.65 | 183 |
| XE422 | 122 | 1.00 | 122 |
| XE472 | 13 | 0.84 | 6 |
| XE475 | 473 | 0.00 | 15 |
| XE532 | 12 | 0.54 | 3 |

## 3. Controls at control-file times, cylinder vs published in_earth_shadow
both 394, ours-only 0, theirs-only 0, ours total 394, theirs total 394, N 63500
(umbra at control-file times: ours total 367, both 367)

Note: control-file time minus (t_start + EXPOSURE/2), per plate: mean -4.5 min, sd 11.4, range -30.0 to +16.8 min. So the control-file times are not simply the mid-exposure times.
