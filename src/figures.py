"""Figures for REPORT.md (static PNG, light surface)."""
import os, sys, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUE, ORANGE, GRAY, TXT, TXT2 = '#257de0', '#f47230', '#9c9c9c', '#1f1f1f', '#6b6b6b'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c8c8c8', 'axes.labelcolor': TXT2, 'xtick.color': TXT2,
                     'ytick.color': TXT2, 'axes.spines.top': False, 'axes.spines.right': False})

# Fig 1: transients in Earth's shadow vs two expectations
d = json.load(open(f'{ROOT}/results/diag_weighting.json'))
dss = json.load(open(f'{ROOT}/results/diag_weighting_dss.json'))
groups = [(dss, 'start/cylinder', 'Published geometry, DSS dates\n(reproduces the published 349)'),
          (d, 'start/cylinder', 'Published geometry,\ncorrected UT dates'),
          (d, 'mid/umbra', 'Mid-exposure, umbra, UT dates\n(geometry of our frozen primary)')]
fig, ax = plt.subplots(figsize=(8.4, 4.2))
w = 0.26
for i, (src, k, lab) in enumerate(groups):
    v = src[k]
    bars = [(v['E_unweighted'], GRAY, 'Expected, every plate weighted equally'),
            (v['E_weighted'], ORANGE, 'Expected, plates weighted by their transient counts'),
            (v['O'], BLUE, 'Observed in shadow')]
    for j, (val, c, name) in enumerate(bars):
        x = i + (j - 1) * (w + 0.02)
        ax.bar(x, val, w, color=c, label=name if i == 0 else None)
        ax.text(x, val + 8, f'{val:.0f}', ha='center', va='bottom', color=TXT, fontsize=9)
ax.set_xticks(range(len(groups))); ax.set_xticklabels([g[2] for g in groups], fontsize=8.5)
ax.set_ylabel('Transients in shadow (GEO, 42,164 km)')
ax.yaxis.grid(True, color='#ececec'); ax.set_axisbelow(True)
ax.legend(frameon=False, loc='upper right', fontsize=8.5)
ax.set_ylim(0, 900)
ax.set_title('Earth shadow: two expectations for the same observed count (post hoc, descriptive)', loc='left', fontsize=10.5, color=TXT)
fig.text(0.01, 0.01, f"Not the frozen test. The frozen primary (plate-symmetry null, UT dates) gives {json.load(open(f'{ROOT}/results/h1_primary.json'))['O']} vs {json.load(open(f'{ROOT}/results/h1_primary.json'))['null_mean']:.1f}.", fontsize=7.5, color=TXT2)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f'{ROOT}/results/fig1_shadow_expectations.png', dpi=160)

# Fig 2: H2 shift-null distribution
import h2_nuclear as N
plates = N.load_plates(); counts = N.load_counts(); TS = N.test_sets(N.load_tests())
des = N.Design(plates, counts); S, n = des.daysums()
lo, hi = N.WINDOWS['[-1,+1]']
null = N.rr_mean(des.window_mask(TS['all'], lo, hi, N.offsets('shift', des.span)), S, n)
obs = N.rr_mean(des.window_mask(TS['all'], lo, hi, [0]), S, n)[0]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.hist(null[np.isfinite(null)], bins=60, color=GRAY, edgecolor='white', linewidth=0.5)
ax.axvline(obs, color=BLUE, lw=2); ax.text(obs, ax.get_ylim()[1] * 0.92, f'  observed RR = {obs:.2f}', color=TXT, fontsize=9)
ax.set_xlabel('Transients per plate, nights within ±1 day of a test vs other nights (RR)')
ax.set_ylabel('Shifted test calendars')
pp = json.load(open(f'{ROOT}/results/h2_primary.json'))['S2a_primary']['p_shift']
ax.set_title(f'Nuclear tests, observing nights only: {len(null)} shifted calendars, p = {pp:.2f} (made after the result)', loc='left', fontsize=10, color=TXT)
fig.tight_layout(); fig.savefig(f'{ROOT}/results/fig2_nuclear_shift_null.png', dpi=160)
print('ok')
