"""Step 7: train RNN, LSTM and GRU models to predict next-day footfall at each station.

Reads data/processed/footfall_daily.csv (step 3). Writes to data/processed/:
    part5_grid_results.csv  one row per trained model (810 rows): settings and errors
    part5_baselines.csv     errors of two simple rules, for comparison
    part5_best_models.csv   the best model for each station (lowest validation MSE)

Takes about 20-40 minutes (810 small networks). Run from the repository root:
    python src/7_forecast_models.py

Choices (made by the team)
- One model per station. Input: the last 5, 7 or 14 days of entries + exits.
  Output: the next day.
- Split by the date being predicted (never at random, so no model learns from the future):
    training   2023 and 2025 (2024 was not published)
    validation 1 January - 30 June 2026 (stops training and chooses settings)
    test       1 July - 14 November 2026 (looked at once, at the end)
- Each station is scaled to 0-1 with the smallest and largest values in its training days.
- Days below 25% of the station's normal level (median of its training days) are treated
  as closures, i.e. missing. A sample is skipped if any of its days are missing.
- Grid: model RNN/LSTM/GRU x window 5/7/14 x hidden units 8/16/32
  x learning rate 0.001/0.003/0.01 x 1 or 2 layers = 162 settings per station.
  Training stops when the validation error has not improved for 30 passes (max 300).
- Errors (MSE, RMSE, MAE, MAPE) are in real passengers. Every window length is scored
  on the same validation and test days (those with 14 valid days before them).
"""

import itertools
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd


import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))  # so recurrent.py is found
from recurrent import Forecaster, gradient_check  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

STATIONS = ["Stratford", "Stratford International", "Stratford High Street",
            "Pudding Mill Lane", "Hackney Wick"]
VAL_START, TEST_START = pd.Timestamp("2026-01-01"), pd.Timestamp("2026-07-01")
MAX_WINDOW = 14
CLOSURE_SHARE = 0.25
GRID = {"cell": ["rnn", "lstm", "gru"], "window": [5, 7, 14], "hidden": [8, 16, 32],
        "lr": [0.001, 0.003, 0.01], "layers": [1, 2]}


def load():
    """Daily entries + exits, one column per station; closures and missing days are NaN."""
    df = pd.read_csv(DATA / "footfall_daily.csv", parse_dates=["date"])
    df = df[df["station"].isin(STATIONS)]
    df["total"] = df["entries"] + df["exits"]
    wide = df.pivot_table(index="date", columns="station", values="total")[STATIONS]
    wide = wide.reindex(pd.date_range(wide.index.min(), wide.index.max(), freq="D"))
    info = {}
    for s in STATIONS:
        train = wide.loc[wide.index < VAL_START, s]
        median = train[train > 0].median()
        closed = wide[s] < CLOSURE_SHARE * median  # includes days with 0 taps
        wide.loc[closed, s] = np.nan
        train = wide.loc[wide.index < VAL_START, s]
        info[s] = {"closure_days": int(closed.sum()), "min": train.min(), "max": train.max()}
    return wide, info


def samples(series, window, lo, hi):
    """Inputs (n, window, 1), scaled targets, real targets, target dates, set name."""
    v = series.to_numpy()
    scaled = (v - lo) / (hi - lo)
    X, y, real, dates, part = [], [], [], [], []
    for t in range(MAX_WINDOW, len(v)):
        d = series.index[t]
        need = MAX_WINDOW if d >= VAL_START else window
        if np.isnan(v[t]) or np.isnan(v[t - need:t]).any():
            continue
        X.append(scaled[t - window:t])
        y.append(scaled[t])
        real.append(v[t])
        dates.append(d)
        part.append("train" if d < VAL_START else "validation" if d < TEST_START else "test")
    return (np.array(X)[:, :, None], np.array(y), np.array(real), pd.DatetimeIndex(dates),
            np.array(part))


def errors(pred, real):
    e = pred - real
    return {"mse": float((e ** 2).mean()), "rmse": float(np.sqrt((e ** 2).mean())),
            "mae": float(np.abs(e).mean()), "mape": float((np.abs(e) / real).mean() * 100)}


def train_one(station, cell, window, hidden, lr, layers, wide, info):
    """Train one network; returns the fitted network and its data."""
    lo, hi = info[station]["min"], info[station]["max"]
    X, y, real, dates, part = samples(wide[station], window, lo, hi)
    tr, va = part == "train", part == "validation"
    net = Forecaster(cell, hidden, layers, seed=0)
    best_epoch, epochs = net.fit(X[tr], y[tr], X[va], y[va], lr)[1:]
    return net, (X, real, part, lo, hi), best_epoch, epochs


def run_one(args):
    station, cell, window, hidden, lr, layers = args
    wide, info = load()
    t0 = time.time()
    net, (X, real, part, lo, hi), best_epoch, epochs = train_one(
        station, cell, window, hidden, lr, layers, wide, info)
    out = {"station": station, "model": cell.upper(), "window": window, "hidden": hidden,
           "lr": lr, "layers": layers, "best_epoch": best_epoch, "epochs_run": epochs,
           "n_train": int((part == "train").sum()), "seconds": round(time.time() - t0, 1)}
    for name, mask in [("val", part == "validation"), ("test", part == "test")]:
        pred = net.predict(X[mask]) * (hi - lo) + lo
        for k, v in errors(pred, real[mask]).items():
            out[f"{name}_{k}"] = v
    return out


def baselines(wide, info):
    """'Yesterday' and 'same day last week', on the same validation and test days."""
    rows = []
    for s in STATIONS:
        _, _, real, dates, part = samples(wide[s], MAX_WINDOW, info[s]["min"], info[s]["max"])
        for name, lag in [("Yesterday", 1), ("Same day last week", 7)]:
            pred = wide[s].reindex(dates - pd.Timedelta(days=lag)).to_numpy()
            row = {"station": s, "model": name}
            for label, p in [("val", "validation"), ("test", "test")]:
                for k, v in errors(pred[part == p], real[part == p]).items():
                    row[f"{label}_{k}"] = v
            rows.append(row)
    return pd.DataFrame(rows)


def main():
    gradient_check()
    print("Gradient check passed (RNN, LSTM, GRU)")
    wide, info = load()
    for s in STATIONS:
        print(f"  {s}: {info[s]['closure_days']} closure days treated as missing")
    base = baselines(wide, info)
    base.to_csv(DATA / "part5_baselines.csv", index=False)

    tasks = [(s, *c) for s in STATIONS for c in itertools.product(*GRID.values())]
    print(f"Training {len(tasks)} models...")
    results = []
    with Pool(2) as pool:
        for i, r in enumerate(pool.imap_unordered(run_one, tasks), 1):
            results.append(r)
            if i % 50 == 0 or i == len(tasks):
                pd.DataFrame(results).to_csv(DATA / "part5_grid_results.csv", index=False)
                print(f"  {i}/{len(tasks)}", flush=True)
    grid = pd.DataFrame(results).sort_values(["station", "model", "val_mse"])
    grid.to_csv(DATA / "part5_grid_results.csv", index=False)
    best = grid.loc[grid.groupby("station")["val_mse"].idxmin()]
    best.to_csv(DATA / "part5_best_models.csv", index=False)

    week = base[base["model"] == "Same day last week"].set_index("station")
    print("\nBest model per station (chosen on validation), test errors:")
    for _, b in best.iterrows():
        print(f"  {b.station}: {b.model}, window {b.window}, hidden {b.hidden}, "
              f"{b.layers} layer(s), lr {b.lr} | test RMSE {b.test_rmse:,.0f} "
              f"(last week: {week.loc[b.station, 'test_rmse']:,.0f}), MAPE {b.test_mape:.1f}%")


if __name__ == "__main__":
    main()
