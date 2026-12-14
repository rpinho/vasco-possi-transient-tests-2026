import pandas as pd, numpy as np, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
M = pd.read_csv(f'{ROOT}/_referee_audit/a_dates_headers.csv'); V = pd.read_csv(f'{ROOT}/_referee_audit/a_dates_vi25.csv')
S = pd.read_csv(f'{ROOT}/results/VI25_selfcheck.csv', dtype={'POSS': str})
b = pd.read_csv(f'{ROOT}/data/plates.csv'); lab = dict(zip(b.region, b.label.str.replace('E', '').str.lstrip('0')))
D = V[V.vday != V.day_shift].merge(M[['reg', 'R-1_PLTRA', 'R0_PLTRA', 'R1_PLTRA', 'obsha']], on='reg')
for _, x in D.iterrows():
    s = S[S.POSS == lab[x.reg]]
    print(x.reg, x.dss, 'rule', x.day_shift, 'VI25', x.vday, 'hdrR(-1,0,1)', np.round([x['R-1_PLTRA'], x.R0_PLTRA, x.R1_PLTRA], 1),
          'VI25 self(-1,0,1)', s[['-1', '0', '1']].round(1).values.tolist(), s[['Obs', 'ObsE']].values.tolist())
print('time-of-day |res|>0.25 min among plates:', V[V.tod_min.abs() > 0.25][['reg', 'vday', 'tod_min']].to_string())
# bundle's own counts
d = pd.read_csv(f'{ROOT}/results/date_check_VI25.csv')
days = np.round(d.dt_h/24); print('bundle csv days', days.value_counts().to_dict())
print('self-check medians', {k: np.median(np.abs(S[k])) for k in ('-1', '0', '1')}, 'n', len(S))
print('self-check: frac best at 0:', (np.argmin(np.abs(S[['-1','0','1']].values),1)==1).mean())
