"""Step 8: forecast every day from the last published day to 31 December 2027.

Uses the best model per station from step 7 (re-trained with the same settings, which
gives the same network). The models predict one day at a time, so each forecast becomes
part of the input for the next day ("recursive" forecasting). Errors build up with
distance, so we first measure how fast this happens.

Writes to data/processed/:
    part5_recursive_check.csv     error by distance ahead, when forecasting the test
                                  period (1 Jul - 14 Nov 2026) without seeing real values
    part5_forecast_2026_2027.csv  daily forecasts, 15 Nov 2026 - 31 Dec 2027
and figures/part5_forecast.png.

Run from the repository root, after step 7:
    python src/8_forecast_2027.py
"""

import importlib.util
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("step7", ROOT / "src" / "7_forecast_models.py")
step7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(step7)

DATA, FIGURES = step7.DATA, ROOT / "figures"
END = pd.Timestamp("2027-12-31")
BLUE, ORANGE, TEXT, MUTED, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e4e3df"


def recursive(net, start_values, lo, hi, n_days, window):
    """Forecast n_days ahead, feeding each forecast back in as input."""
    seq = list((np.asarray(start_values) - lo) / (hi - lo))
    out = []
    for _ in range(n_days):
        p = float(net.predict(np.array(seq[-window:])[None, :, None])[0])
        seq.append(p)
        out.append(p * (hi - lo) + lo)
    return np.array(out)


def last_window(series, end, window):
    """The `window` days before `end`; a missing day is filled with the value a week earlier."""
    w = series[series.index < end].iloc[-window:]
    return w.fillna(series.shift(7).reindex(w.index)).to_numpy()


def main():
    wide, info = step7.load()
    best = pd.read_csv(DATA / "part5_best_models.csv").set_index("station")
    last = wide.index.max()
    days = pd.date_range(last + pd.Timedelta(days=1), END, freq="D")
    checks, forecasts = [], []
    for s in step7.STATIONS:
        b = best.loc[s]
        net, (X, real, part, lo, hi), _, _ = step7.train_one(
            s, b.model.lower(), int(b.window), int(b.hidden), float(b.lr), int(b.layers), wide, info)
        val = part == "validation"
        val_mse = (((net.predict(X[val]) * (hi - lo) + lo) - real[val]) ** 2).mean()
        assert np.isclose(val_mse, b.val_mse, rtol=1e-6), f"{s}: re-trained model differs"

        # How fast do recursive forecasts drift? Start on 1 July 2026, never see real values.
        test_days = pd.date_range(step7.TEST_START, last, freq="D")
        pred = recursive(net, last_window(wide[s], step7.TEST_START, int(b.window)), lo, hi,
                         len(test_days), int(b.window))
        check = pd.DataFrame({"station": s, "days_ahead": np.arange(1, len(test_days) + 1),
                              "forecast": pred, "actual": wide[s].reindex(test_days).to_numpy()})
        checks.append(check.dropna())

        # The forecast itself.
        pred = recursive(net, last_window(wide[s], last + pd.Timedelta(days=1), int(b.window)),
                         lo, hi, len(days), int(b.window))
        tail = wide[s].iloc[-56:]
        usual = tail.groupby(tail.index.day_of_week).median()  # same weekday, last 8 weeks
        forecasts.append(pd.DataFrame({
            "date": days.date, "day_of_week": days.day_name(), "station": s, "model": b.model,
            "days_ahead": np.arange(1, len(days) + 1), "forecast": pred.round(),
            "usual_level": usual.reindex(days.day_of_week).to_numpy().round()}))

    check = pd.concat(checks)
    check["abs_pct_error"] = (check["forecast"] - check["actual"]).abs() / check["actual"] * 100
    check["distance"] = pd.cut(check["days_ahead"], [0, 7, 14, 28, 60, 1000],
                               labels=["1-7 days", "8-14 days", "15-28 days", "29-60 days", "61+ days"])
    summary = check.pivot_table(index="station", columns="distance", values="abs_pct_error",
                                aggfunc="mean", observed=True).round(1)
    summary.to_csv(DATA / "part5_recursive_check.csv")
    print("Recursive forecast error (MAPE, %) by distance ahead, test period:\n", summary)

    fc = pd.concat(forecasts)
    fc.to_csv(DATA / "part5_forecast_2026_2027.csv", index=False)

    fig, axes = plt.subplots(len(step7.STATIONS), 1, figsize=(10, 11), dpi=150, sharex=True)
    for ax, s in zip(axes, step7.STATIONS):
        real = wide.loc[wide.index >= "2026-05-01", s] / 1000
        f = fc[fc["station"] == s]
        ax.plot(real.index, real, color=TEXT, lw=0.8, label="Real")
        ax.plot(pd.to_datetime(f["date"]), f["forecast"] / 1000, color=ORANGE, lw=0.8,
                label="Forecast")
        ax.axvspan(last, last + pd.Timedelta(days=14), color=BLUE, alpha=0.08, lw=0,
                   label="First 14 days (most reliable)")
        ax.set_title(f"{s} ({best.loc[s, 'model']})", loc="left", fontsize=10, color=TEXT)
        ax.set_ylabel("thousands", fontsize=8, color=MUTED)
        ax.yaxis.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=8, ncol=3, loc="upper left",
               bbox_to_anchor=(0.01, 0.965))
    fig.suptitle("Daily entries + exits: real data and forecast to the end of 2027",
                 x=0.01, ha="left", fontsize=12, color=TEXT)
    fig.text(0.01, 0.005, "Forecasts repeat recent weekly patterns; they do not include events, "
             "holidays or long-term growth. Source: TfL station footfall. Powered by TfL Open Data.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.015, 1, 0.945))
    fig.savefig(FIGURES / "part5_forecast.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
