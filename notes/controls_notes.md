# Controls notes (2026-12-13)
H1 C1a exact injected expectation (uniform-based M; XE422 fully shadowed, glints dropped there):
g=0.1: R_inj 0.924 vs recovered 0.934; g=0.2: 0.844 vs 0.862; g=0.33: 0.732 vs 0.762; g=0.5: 0.574 vs 0.610.
**Correction (referee R1):** the R_inj values above used a 1-g approximation and are wrong. The expected ratio with the
eight-image denominator is (1-g)M/[(1-g)M+gB], M = 425, B = 271.14: 0.934 / 0.862 / 0.761 / 0.611, which the recovered
values match.
All within 0.05. Detection at g=0.33: 0.945 (>= 0.8). C1b FP 0.0625 (in [0.02, 0.08]). PASS.
C1a at g=0: det 0.09 (18/200); base catalogs share the real per-plate dihedral orbits, so replicates are not independent.
C1c: planted at mid, evaluated at mid-20 / mid / mid+20 min: det 0.95 / 0.92 / 0.63; R1 0.772 / 0.758 / 0.856.
H2 C2a FAILED (0.785 at 200; 0.738 at 1000; power curve RR 1.2:0.20, 1.45:0.72, 1.68:0.98, 2.0:1.0). C2b PASS (0.036).


H3 C3a: line recovery 0.9845; A4 detection 0.17 at m=20 (FAILED frozen 0.8). Power (A2, 50 reps): m=20: A4 0.14, A5 0.54,
maxline 0.02; m=50: A4 0.74, A5 1.0; m=100: A4 1.0, A5 1.0; m=200: 1.0/1.0. maxline has no power (N-b nulls already have
5–7-point lines: median 5, 95% 6, 99% 7). N-b ref: A4 251.0 ± 19.5, A5 14.1 ± 4.6.
