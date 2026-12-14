# Referee R3 audit files
- a_dates.py / a_dates.log / a_dates_*.csv: day offsets and |HA+OBSHA| residuals recomputed from the raw DSS headers and VI/25.
- a_dis.py / a_dis.log: the header-rule vs VI/25 disagreements, with VI/25's own hour-angle check.
- c_numbers.py / c_numbers.log: every v1.0/v1.1 comparison number recomputed from results/ and results/v1.0_dss_dates/.
- d_epoch.py / d_epoch.log: third date source, the STScI plate-list Epoch column.
- e_noheader.py / e_noheader.log: day shifts for the 9 H2 plates without a DSS header.
- rerun/: H1 and H2 primaries rerun from a copy of src/ (outputs byte-identical to results/).
- b_vi_dates.py, rerun_vi/: sensitivity rerun with VI/25 day offsets on the 13 clean-match disagreement plates,
  XE389 -> 0 (results_vi13/), then also XE217 at its VI/25 date 1950-05-16T05:03 UT (results/; H1 only, H2 uses the plate list).
Local absolute paths in logs were replaced by <local-path>.
