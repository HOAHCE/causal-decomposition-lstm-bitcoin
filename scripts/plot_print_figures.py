"""Redraw three figures at print size (larger fonts) from the data snapshot.

Outputs (written to outputs/print_figures/):
  partition.png  - data partition for the four test folds and the 70:20:10 split
  data.png       - closing price (log axis) and daily log return with the test folds shaded
  edge_effect.png - components at the origin of 30 January 2025 from the causal 730-day window and from the
                   full-series decomposition (STL, VMD, CEEMDAN)

Usage (from the repository root):  python scripts/plot_print_figures.py
"""
import os, time
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as mdates
from statsmodels.tsa.seasonal import STL
from vmdpy import VMD
from PyEMD import CEEMDAN
plt.rcParams.update({'font.size': 10, 'axes.titlesize': 10, 'axes.labelsize': 9.5, 'xtick.labelsize': 9,
                     'ytick.labelsize': 9, 'legend.fontsize': 9, 'font.family': 'DejaVu Sans'})
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs' / 'print_figures'
OUT.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(ROOT / 'data' / 'BTCUSDT_1d_snapshot.csv', parse_dates=['timestamps'])
dates = pd.DatetimeIndex(df['timestamps']); x = np.log(df['close'].values)
# Same decomposition settings as CONFIG in the notebook.
CFG = dict(stl=dict(period=7, seasonal=13, trend=365, robust=True), vmd=dict(alpha=1500, tau=0.25, K=5, DC=0, init=1, tol=1e-7),
           ceemdan=dict(trials=100, epsilon=0.005, noise_seed=42, max_imf=5))
def decompose(method, seg):
    seg = np.asarray(seg, float)
    if method == 'STL':
        p = CFG['stl']; r = STL(seg, period=p['period'], seasonal=p['seasonal'], trend=p['trend'], robust=p['robust']).fit()
        return np.vstack([r.trend, r.seasonal, r.resid])
    if method == 'VMD':
        p = CFG['vmd']; off = len(seg) % 2
        u, _, om = VMD(seg[off:], p['alpha'], p['tau'], p['K'], p['DC'], p['init'], p['tol'])
        u = u[np.argsort(om[-1, :])]
        if off: u = np.hstack([np.full((u.shape[0], 1), np.nan), u])
        return np.vstack([u, seg - u.sum(axis=0)])
    p = CFG['ceemdan']; c = CEEMDAN(trials=p['trials'], epsilon=p['epsilon'], parallel=False); c.noise_seed(p['noise_seed'])
    out = c(seg, max_imf=p['max_imf']); n_t = p['max_imf'] + 1
    if out.shape[0] < n_t: out = np.vstack([out[:-1], np.zeros((n_t - out.shape[0], len(seg))), out[-1:]])
    elif out.shape[0] > n_t: out = np.vstack([out[:n_t - 1], out[n_t - 1:].sum(axis=0, keepdims=True)])
    return out
W, show = 730, 120
t_star = int(np.where(dates == pd.Timestamp('2025-01-30'))[0][0])
panels = {'STL': ([0, 2], ['trend', 'remainder']), 'VMD': ([0, 4], ['mode 1', 'mode 5']), 'CEEMDAN': ([0, 5], ['IMF 1', 'residue'])}
fig, axes = plt.subplots(3, 2, figsize=(7.4, 6.6))
for r_i, m in enumerate(['STL', 'VMD', 'CEEMDAN']):
    t0 = time.time()
    causal = decompose(m, x[t_star - W + 1:t_star + 1])
    full = decompose(m, x)[:, t_star - W + 1:t_star + 1]
    print(m, f'{time.time() - t0:.1f}s', flush=True)
    d = dates[t_star - show + 1:t_star + 1]
    for c_i, (comp, nm) in enumerate(zip(*panels[m])):
        ax = axes[r_i, c_i]
        ax.plot(d, full[comp, -show:], color='#c0392b', lw=1.3, ls='--', label='full series (uses later data)')
        ax.plot(d, causal[comp, -show:], color='#1f5fa8', lw=1.3, label='causal window (data up to t)')
        ax.axvline(dates[t_star], color='k', lw=0.8)
        ax.set_title(f'({"abcdef"[2 * r_i + c_i]}) {m} {nm}', loc='left')
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[10, 12, 2]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
        ax.grid(alpha=0.3, lw=0.5)
        if c_i == 0: ax.set_ylabel('log USDT')
axes[0, 0].legend(loc='upper left', frameon=False)
fig.tight_layout(h_pad=0.8, w_pad=1.2)
fig.savefig(OUT / 'edge_effect.png', dpi=300)
# ---- price and returns
r = np.diff(x); folds = [('2024-11-01', '2025-04-30'), ('2025-05-01', '2025-10-31'), ('2025-11-01', '2026-04-30'), ('2026-05-01', '2026-10-31')]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.4, 4.3), sharex=True, gridspec_kw={'height_ratios': [1.1, 1]})
a1.semilogy(dates, df['close'].values, color='k', lw=0.8); a1.set_ylabel('Close (USDT, log axis)')
a2.plot(dates[1:], r, color='#1f5fa8', lw=0.5); a2.set_ylabel('Daily log return')
for k, (s, e) in enumerate(folds):
    for a in (a1, a2):
        a.axvspan(pd.Timestamp(s), pd.Timestamp(e), color=['#f6d7b0', '#fbe9d3'][k % 2], lw=0)
    a1.text(pd.Timestamp(s) + (pd.Timestamp(e) - pd.Timestamp(s)) / 2, 2.2e5, f'F{k + 1}', ha='center', fontsize=8.5)
a1.set_ylim(2.5e3, 3.2e5)
for a in (a1, a2): a.grid(alpha=0.3, lw=0.5)
a1.set_title('(a) Closing price', loc='left'); a2.set_title('(b) Daily log return', loc='left')
fig.tight_layout(h_pad=0.6)
fig.savefig(OUT / 'data.png', dpi=300)
# ---- data partition
rows = [('F1', '2019-08-17', '2024-05-04', '2024-10-31', '2025-04-30'), ('F2', '2019-08-17', '2024-11-01', '2025-04-30', '2025-10-31'),
        ('F3', '2019-08-17', '2025-05-04', '2025-10-31', '2026-04-30'), ('F4', '2019-08-17', '2025-11-01', '2026-04-30', '2026-10-31'),
        ('H70', '2019-08-17', '2024-01-26', '2025-11-28', '2026-10-31')]
T = pd.Timestamp
fig, ax = plt.subplots(figsize=(7.4, 2.6))
for i, (nm, a, b, c, e) in enumerate(rows[::-1]):
    ax.barh(i, (T(a) - T('2017-08-17')).days, left=mdates.date2num(T('2017-08-17')), color='#cccccc', height=0.6)
    ax.barh(i, (T(b) - T(a)).days, left=mdates.date2num(T(a)), color='#1f5fa8', height=0.6)
    ax.barh(i, (T(c) - T(b)).days, left=mdates.date2num(T(b)), color='#e69f00', height=0.6)
    ax.barh(i, (T(e) - T(c)).days, left=mdates.date2num(T(c)), color='#c0392b', height=0.6)
ax.set_yticks(range(5)); ax.set_yticklabels([r[0] for r in rows[::-1]])
ax.xaxis_date(); ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color='#cccccc', label='decomposition history only'), Patch(color='#1f5fa8', label='training'),
                   Patch(color='#e69f00', label='validation'), Patch(color='#c0392b', label='test')],
          loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=4, frameon=False)
ax.grid(axis='x', alpha=0.3, lw=0.5)
fig.tight_layout()
fig.savefig(OUT / 'partition.png', dpi=300)
print('Figures written to', OUT)
