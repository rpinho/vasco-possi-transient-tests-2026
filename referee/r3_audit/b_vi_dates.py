"""Sensitivity: replace the header-rule day shift by the VI/25 day offset where VI/25 is a clean match
(offset in {-1,0,1}, time of day within 0.25 min). Writes rerun_vi/data/plates.csv."""
import os, pandas as pd, numpy as np
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
p = pd.read_csv(f'{ROOT}/data/plates.csv', dtype=str)
V = pd.read_csv(f'{A}/a_dates_vi25.csv')
ok = V[(V.vday.abs() <= 1) & (V.tod_min.abs() < 0.25)].set_index('reg').vday.astype(int)
ch = []
for i, r in p.iterrows():
    if r.region in ok.index and int(r.day_shift) != ok[r.region]:
        ch.append((r.region, r.day_shift, ok[r.region]))
        p.at[i, 'day_shift'] = str(ok[r.region])
        p.at[i, 't_utc'] = (pd.Timestamp(r.t_decoded_utc) + pd.Timedelta(days=int(ok[r.region]))).isoformat()[:19]
print('changed', len(ch), ch)
p.to_csv(f'{A}/rerun_vi/data/plates.csv', index=False)
