# Results of the reported run

All files were written by `notebooks/causal_decomposition_benchmark.ipynb` with `QUICK_TEST = False`.
"Causal" models use the walk-forward decomposition; "(leaky)" models use one decomposition of the full series and
serve only as a reference for measuring look-ahead leakage. Folds F1–F4 are the four six-month test blocks
(1 Nov 2024 – 31 Oct 2026) pooled in the main results; H70 is the secondary 70:20:10 split.

## Tables (`tables/`, CSV; all of them also in `all_tables.xlsx`)

| File | Content |
|---|---|
| `T_data_quality.csv` | data checks of the snapshot |
| `T_folds.csv` | training, validation and test dates and sizes for every fold |
| `T_return_stats.csv` | daily log-return statistics per test fold; the root mean square equals the random-walk RMSE |
| `T_integrity_checks.csv` | maximum gap between the sum of component targets and the log return (causal and leaky) |
| `T_decomposition_diagnostics.csv` | STL seasonal strength, VMD reconstruction error, number of CEEMDAN components per window |
| `T_parameters.csv` | number of LSTMs, units and trainable parameters per model |
| `T_hyperparameters.csv` | all experiment settings and software versions |
| `T_main_accuracy_raw.csv` | pooled accuracy (F1–F4): mean and standard deviation over seeds of RMSE, MAE, ME, U2, R²_OS, DA and level R² |
| `T_main_accuracy.csv` | the same, formatted as mean ± SD |
| `T_fold_rmse.csv`, `T_fold_u2.csv` | RMSE and U2 per fold (F1–F4, H70) |
| `T_dm_vs_rw.csv` | one-sided Diebold–Mariano (HLN) tests of every model against the random walk, squared and absolute loss, with Holm adjustment |
| `T_dm_pairwise.csv` | two-sided pairwise Diebold–Mariano (HLN) tests between all causal models, with Holm adjustment |
| `T_leakage_inflation.csv` | causal versus leaky RMSE and the inflation in % of the causal RMSE |
| `T_holdout_70_20_10.csv` | accuracy for the single 70:20:10 split |
| `T_placebo.csv` | placebo test on a simulated random walk |

Errors are on daily log returns (forecasts are anchored at the last observed log price). U2 = RMSE / RMSE of the
random walk; R²_OS = 1 − MSE / MSE of the random walk; DA = share of days with the correct sign of the forecast
change; ME = mean of (observed − forecast), positive values mean under-forecasting.

## Figures (`figures/`, PNG, 300 dpi)

| File | Content |
|---|---|
| `F_partition_BTCUSDT.png` | data partition for the four folds and the 70:20:10 split |
| `F_data_BTCUSDT.png` | daily closing price (log axis) and daily log return; test folds shaded |
| `F_decomposition_STL_BTCUSDT.png`, `F_decomposition_VMD_BTCUSDT.png`, `F_decomposition_CEEMDAN_BTCUSDT.png` | full-sample decompositions (illustration only) |
| `F_edge_effect_BTCUSDT.png` | components at one origin from the causal window and from the full-series decomposition |
| `F_forecasts_BTCUSDT.png` | seed-averaged causal forecasts over all test folds and the last 60 test days |
| `F_rolling_rmse_BTCUSDT.png` | 90-day rolling RMSE of the causal models |
| `F_error_distribution_BTCUSDT.png` | distribution of test errors and mean error per model |
| `F_leakage_BTCUSDT.png` | test RMSE of the hybrids under causal and full-series decomposition |

## Other files

| File | Content |
|---|---|
| `results_summary.json` | key numbers of the run: data metadata, folds, metrics per model, leakage inflation, placebo results |
| `logs/run_config.json` | `CONFIG` and software versions of the run |
| `logs/data_meta.json` | data provenance, checksum and quality checks |
| `logs/main_BTCUSDT_train_log.csv`, `logs/placebo_train_log.csv` | epochs run, best epoch and validation loss per LSTM fit (last session of the run) |
| `logs/main_BTCUSDT_arima_orders.csv`, `logs/placebo_arima_orders.csv` | ARIMA orders selected by AIC (last session of the run) |
