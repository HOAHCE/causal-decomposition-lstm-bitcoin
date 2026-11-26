# Causal versus full-series signal decomposition for one-day-ahead Bitcoin forecasting with LSTM

Code, data and results of a controlled experiment on decomposition-based LSTM forecasting of daily Bitcoin prices.
An undecomposed LSTM is compared with three decomposition–LSTM hybrids:

* **STL-LSTM**: seasonal-trend decomposition using loess;
* **VMD-LSTM**: variational mode decomposition;
* **CEEMDAN-LSTM**: complete ensemble empirical mode decomposition with adaptive noise.

Each hybrid trains one LSTM per component and sums the component forecasts. The question is whether the
decomposition improves one-day-ahead forecasts **when it uses only information available at the forecast origin**.
Every decomposition is therefore recomputed on a 730-day window that ends at each origin (walk-forward). The same
hybrids are also run with a single decomposition of the full series, which leaks future information into the
inputs, to measure how much look-ahead leakage inflates apparent accuracy.

The whole experiment is in one notebook, [`notebooks/causal_decomposition_benchmark.ipynb`](notebooks/causal_decomposition_benchmark.ipynb).
Its stored cell outputs are those of the reported run, and every table and figure in [`results/`](results/) was
written by it.

## Main results

Pooled over four six-month test folds (1 November 2024 – 31 October 2026, 730 test days). Errors are daily log
returns; U2 is the RMSE relative to the random walk (U2 < 1 means more accurate than the random walk); R²_OS is the
out-of-sample R² relative to the random walk; DA is directional accuracy; p is the one-sided Diebold–Mariano test
(Harvey–Leybourne–Newbold correction, squared loss) of "more accurate than the random walk", after Holm adjustment.
Means over five seeds (three for the full-series variants); ± is the standard deviation over seeds.

| Model | RMSE | MAE | ME | U2 | R²_OS | DA | p |
|---|---|---|---|---|---|---|---|
| Random walk (RW) | 0.02298 | 0.01604 | +0.00014 | 1.000 | +0.000 | – | – |
| ARIMA | 0.02302 | 0.01607 | −0.00091 | 1.001 | −0.003 | 0.500 | 1.0000 |
| LSTM | 0.02299 | 0.01608 | −0.00056 | 1.000 ± 0.002 | −0.000 | 0.486 | 1.0000 |
| LSTM-L (capacity-matched) | 0.02302 | 0.01611 | −0.00071 | 1.002 ± 0.001 | −0.003 | 0.493 | 1.0000 |
| STL-LSTM, causal | 0.02384 | 0.01685 | +0.00029 | 1.037 ± 0.006 | −0.076 | 0.493 | 1.0000 |
| VMD-LSTM, causal | 0.02612 | 0.01893 | +0.00047 | 1.137 ± 0.008 | −0.292 | 0.494 | 1.0000 |
| CEEMDAN-LSTM, causal | 0.03550 | 0.02669 | −0.00089 | 1.545 ± 0.022 | −1.386 | 0.515 | 1.0000 |
| STL-LSTM, full series (leaky) | 0.02157 | 0.01545 | +0.00039 | 0.938 ± 0.002 | +0.120 | 0.594 | <0.0001 |
| VMD-LSTM, full series (leaky) | 0.01408 | 0.01054 | +0.00022 | 0.612 ± 0.001 | +0.625 | 0.773 | <0.0001 |
| CEEMDAN-LSTM, full series (leaky) | 0.00975 | 0.00709 | −0.00015 | 0.424 ± 0.002 | +0.820 | 0.843 | <0.0001 |

* With causal decomposition, no model beats the random walk, and all three hybrids are significantly less accurate
  than the undecomposed LSTM (two-sided pairwise tests, Holm-adjusted p ≤ 0.0072; [`T_dm_pairwise`](results/tables/T_dm_pairwise.csv)).
* With full-series decomposition, the ranking reverses. The apparent RMSE reduction relative to the causal version
  is 9.5% for STL, 46.1% for VMD and 72.5% for CEEMDAN ([`T_leakage_inflation`](results/tables/T_leakage_inflation.csv)).
* The ranking is the same in every fold and in a single 70:20:10 split ([`T_fold_u2`](results/tables/T_fold_u2.csv)).
* **Placebo test.** On a simulated Gaussian random walk, which contains nothing to forecast, the causal models do not
  beat the random-walk forecast, whereas the full-series hybrids still appear to (U2 = 0.932, 0.578 and 0.509;
  directional accuracy 64%, 81% and 86%; [`T_placebo`](results/tables/T_placebo.csv)).

## Repository structure

```
.
├── data/
│   ├── BTCUSDT_1d_snapshot.csv          frozen Binance BTCUSDT daily candles (input data)
│   ├── BTCUSDT_1d_snapshot.meta.json    provenance and SHA-256 checksum
│   └── README.md                        data description
├── notebooks/
│   └── causal_decomposition_benchmark.ipynb   complete experiment (executed; outputs of the reported run)
├── results/
│   ├── tables/        all result tables (CSV, one file per table) and all_tables.xlsx
│   ├── figures/       all figures written by the notebook (PNG, 300 dpi)
│   ├── logs/          run configuration, software versions, data checks, training and ARIMA logs
│   ├── results_summary.json
│   └── README.md      description of every output file
├── scripts/
│   └── plot_print_figures.py   redraws the partition, data and end-effect figures with larger fonts
├── requirements.txt
├── CITATION.cff
└── LICENSE
```

## Data

Binance spot **BTCUSDT daily candles** (UTC; each candle opens at 00:00 UTC) from **17 August 2017**, the first
trading day of the pair on Binance, to **31 October 2026**: 3,363 consecutive days without gaps or duplicated dates.
The unadjusted closing price is used. The snapshot is identified by its SHA-256 checksum
`aefd9bbb87aa4da481af5e34de037cd20ca4f84cc46a8576ade48be4d0c9d279`, which the notebook checks on every run. See
[`data/README.md`](data/README.md) for the columns and the data-quality checks.

## Experimental design

| Item | Setting |
|---|---|
| Target | one-day-ahead log closing price x(t+1), forecast anchored at x(t), so errors equal log-return errors |
| Input | last L = 30 values of the log price (baseline) or of each component, minus the value at the origin |
| Causal decomposition | recomputed at every origin on the W = 730-day window ending at t; the first 729 days are decomposition history only |
| Leaky reference | one decomposition of the full series, otherwise identical |
| STL | period 7, seasonal window 13, trend window 365, robust; 3 components |
| VMD | K = 5, α = 1500, τ = 0.25, tolerance 1e-7, no DC mode, uniform initialization; 5 modes + reconstruction residual |
| CEEMDAN | 100 trials, ε = 0.005, at most 5 IMFs + residue, noise seed 42; 6 components |
| LSTM | 2 layers × 64 units, dropout 0.2, linear output; LSTM-L: 2 × 158 units (301,623 parameters, matched to the six-component hybrids) |
| Training | Adam (learning rate 0.001), MSE loss, batch 32, at most 100 epochs, early stopping (patience 15, best weights), ReduceLROnPlateau (factor 0.5, patience 7, minimum 1e-6) |
| Scaling | inputs and targets divided by their training-set standard deviation, per fold and component |
| Evaluation | expanding window; four six-month test folds F1–F4 (1 Nov 2024 – 31 Oct 2026), each with a 180-day validation block; models retrained for every fold; secondary 70:20:10 split (H70) |
| Seeds | 1, 7, 42, 123, 2025 (full-series variants: 1, 7, 42; placebo: 1, 7) |
| Benchmarks | random walk; ARIMA (ARMA(p, q) with constant on log returns, p, q ≤ 2 by AIC); LSTM; LSTM-L |
| Metrics | RMSE, MAE, mean error, Theil's U2, out-of-sample R², directional accuracy |
| Tests | Diebold–Mariano with Harvey–Leybourne–Newbold correction (squared and absolute loss); one-sided against the random walk, two-sided pairwise; Holm adjustment |
| Placebo | Gaussian random walk of 1,600 days with the volatility of Bitcoin returns before the first validation block; 180-day validation and test blocks |

All settings are in the `CONFIG` dictionary of the notebook and are also recorded in
[`results/logs/run_config.json`](results/logs/run_config.json) and [`T_hyperparameters`](results/tables/T_hyperparameters.csv).

### Integrity checks

The notebook stops if any of these checks fails ([`T_integrity_checks`](results/tables/T_integrity_checks.csv)):

1. **No look-ahead:** recomputing a decomposition from a series truncated at the origin reproduces the stored causal
   inputs exactly.
2. **Alignment:** the component targets add up to the realized log return (maximum discrepancy below 5e-15 for all
   three methods; for VMD because the reconstruction residual is kept as a component).
3. **Baseline alignment:** the last input value equals x(t).

## Reproducing the results

### 1. Environment

The reported run used Python 3.13 with the versions recorded in `results/logs/run_config.json`
(TensorFlow 2.21.0, Keras 3.13.2, EMD-signal 1.10.0, vmdpy 0.2, statsmodels 0.15.0). The smoke test below also
runs without errors with NumPy 2.5 and pandas 3.0 on a CPU-only machine.

```bash
git clone https://github.com/HOAHCE/causal-decomposition-lstm-bitcoin.git
cd causal-decomposition-lstm-bitcoin
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Smoke test (about 10–30 minutes)

```bash
cd notebooks
QUICK_TEST=1 jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 \
    --output /tmp/quick_run.ipynb causal_decomposition_benchmark.ipynb
```

The quick configuration uses a shorter sample, one fold, one seed and three epochs. It only checks that the pipeline
runs end to end; its numbers are not meaningful. Outputs go to `outputs/quick/`.

### 3. Full run

Open `notebooks/causal_decomposition_benchmark.ipynb`, keep `QUICK_TEST = False` and run all cells, or:

```bash
cd notebooks
jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 \
    --output full_run.ipynb causal_decomposition_benchmark.ipynb
```

Outputs are written to `outputs/full/` (set the environment variable `OUT_DIR` to use another folder). The causal
CEEMDAN decomposition takes about 1.5–3 CPU hours, VMD and STL less than 30 minutes, and the roughly 710 LSTM fits
about 6–9 hours on a Colab T4 GPU. The run can be interrupted: on restart, finished decomposition chunks and saved
predictions are reused.

**Google Colab:** in a new notebook run `!git clone https://github.com/HOAHCE/causal-decomposition-lstm-bitcoin.git`
and `%cd causal-decomposition-lstm-bitcoin/notebooks`, then open `causal_decomposition_benchmark.ipynb` from that
folder. To keep results across disconnects, mount Google Drive and set `os.environ['OUT_DIR']` to a Drive folder
before the configuration cell.

### 4. Comparing with the stored results

Compare `outputs/full/tables/*.csv` with `results/tables/*.csv`. With deterministic TensorFlow ops, the same
software versions and the same hardware type, the LSTM results should match closely. Different hardware or library
versions can change the last digits of the LSTM metrics; the random walk, ARIMA, decomposition diagnostics and
integrity checks do not depend on the hardware.

### Print-size figures

```bash
python scripts/plot_print_figures.py
```

redraws the data partition, the price and return series, and the causal versus full-series components at one
origin with larger fonts (about 20 seconds; output in `outputs/print_figures/`).

## Notes

* Per-day forecasts (`preds/`, one file per model, fold and seed) and cached decompositions (`cache/`) are produced
  by the notebook in the output folder and are not stored in this repository.
* `results/logs/main_BTCUSDT_train_log.csv` and the ARIMA order logs were written by the last session of the
  reported run, which completed the remaining fits; the run configuration and software versions are in
  `results/logs/run_config.json`.
* The full-series ("leaky") variants are a diagnostic reference only. They must not be used as forecasting models.

## License

Code: MIT License (see [`LICENSE`](LICENSE)). The data in `data/` are public Binance market data, redistributed
unchanged for reproducibility; use of the data is subject to Binance's terms. Tables and figures in `results/` may be
reused with attribution.

## Citation

If you use this code or data, please cite this repository (see [`CITATION.cff`](CITATION.cff)). The citation will be
updated with the related article once it is published.
