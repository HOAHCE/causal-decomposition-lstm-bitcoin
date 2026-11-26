# Data

`BTCUSDT_1d_snapshot.csv` contains Binance spot daily candles (klines) for BTCUSDT in UTC; each candle opens at
00:00 UTC. It covers 17 August 2017 (the first Binance candle of the pair) to 31 October 2026: 3,363 rows, one per
calendar day.

| Column | Description |
|---|---|
| `timestamps` | candle date (UTC, `YYYY-MM-DD`) |
| `open`, `high`, `low`, `close` | prices in USDT (unadjusted) |
| `volume` | traded volume in BTC |
| `amount` | traded value in USDT (quote volume) |
| `taker` | taker buy share of the traded volume, as provided in the source file (not used) |

Only `close` is used by the forecasting models; `volume` is used to detect an incomplete last candle.

**Integrity.** SHA-256 of `BTCUSDT_1d_snapshot.csv`:
`aefd9bbb87aa4da481af5e34de037cd20ca4f84cc46a8576ade48be4d0c9d279` (also stored in
`BTCUSDT_1d_snapshot.meta.json`). The notebook recomputes the checksum and warns if it differs.

```bash
sha256sum data/BTCUSDT_1d_snapshot.csv        # macOS: shasum -a 256 data/BTCUSDT_1d_snapshot.csv
```

**Quality checks** (written by the notebook to `results/logs/data_meta.json` and `results/tables/T_data_quality.csv`):
no duplicated or unsorted dates, no non-positive prices, no inconsistent open–high–low–close records, no calendar
gaps, and a complete last candle. The largest absolute daily log return is −0.503 (12 March 2020).

**Source and terms.** Public market data from Binance, redistributed unchanged so that the experiment can be
reproduced exactly. Use of the data is subject to Binance's terms of use.
