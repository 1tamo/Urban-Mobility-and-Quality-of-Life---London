"""Step 9: match-day pressure, alert levels and the redistribution test.

Reads footfall_daily.csv, data/events_calendar.csv and part5_forecast_2026_2027.csv
(step 8). Writes to data/processed/:
    part6_alerts_history.csv       every real station-day: ratio to usual, extra
                                   passengers, alert level, event day or not
    part6_redistribution_test.csv  one row per past event day
    part6_alerts_2026_2027.csv     expected alert level for each future day
and figures/part6_match_day_alerts.png.

Definitions (chosen by the team)
- ratio = footfall / usual level. Usual level = median of the same weekday over the
  previous 8 weeks (earlier days only).
- Alert levels: green below 1.2, yellow 1.2-1.5, orange 1.5-2.0 (a pressure day),
  red 2.0 or more.
- Redistribution is supported on an event day if at least one nearby station's ratio is
  higher than Stratford's.
- Future match days: expected ratio = the station's median ratio on 2026 match days.
  Future days without an event get an alert only up to 14 days ahead, because the
  forecasts drift after that (see part5_recursive_check.csv).

Run from the repository root, after step 8:
    python src/9_match_day_alerts.py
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
EVENTS = ROOT / "data" / "events_calendar.csv"
HUB = "Stratford"
LEVELS = [(1.2, "green"), (1.5, "yellow"), (2.0, "orange"), (np.inf, "red")]
COLOURS = {"green": "#1baf7a", "yellow": "#f2c94c", "orange": "#eb6834", "red": "#e34948"}
TEXT, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def level(r):
    if pd.isna(r):
        return np.nan
    return next(name for upper, name in LEVELS if r < upper)


def main():
    wide, _ = step7.load()
    usual = pd.DataFrame(index=wide.index, columns=wide.columns, dtype=float)
    for s in wide:
        for d in range(7):
            x = wide[s][wide.index.day_of_week == d]
            usual.loc[x.index, s] = x.shift(1).rolling(8, min_periods=4).median()
    ratio = wide / usual
    events = pd.read_csv(EVENTS, parse_dates=["date"])
    event_days = set(events["date"])
    last = wide.index.max()

    # 1. Alert levels on real days
    hist = pd.DataFrame({"ratio": ratio.stack(), "actual": wide.stack(), "usual": usual.stack()})
    hist = hist.dropna().reset_index().rename(columns={"level_0": "date", "level_1": "station"})
    hist.columns = ["date", "station", "ratio", "actual", "usual"]
    hist["extra_passengers"] = (hist["actual"] - hist["usual"]).round()
    hist["alert"] = hist["ratio"].map(level)
    hist["event_day"] = hist["date"].isin(event_days)
    hist.round({"ratio": 3, "usual": 0}).to_csv(DATA / "part6_alerts_history.csv", index=False)
    counts = hist.pivot_table(index=["station", "event_day"], columns="alert", values="ratio",
                              aggfunc="count", fill_value=0).reindex(columns=list(COLOURS), fill_value=0)
    print("Alert levels on real days (number of days):\n", counts, "\n")

    # 2. Redistribution test on past event days
    rows = []
    for d in sorted(x for x in event_days if x <= last):
        r, extra = ratio.loc[d], wide.loc[d] - usual.loc[d]
        others = r.drop(HUB).dropna()
        if pd.isna(r[HUB]) or others.empty:
            continue
        rows.append({"date": d.date(), "stratford_ratio": round(r[HUB], 2),
                     "highest_neighbour": others.idxmax(),
                     "highest_neighbour_ratio": round(others.max(), 2),
                     "supports_redistribution": bool(others.max() > r[HUB]),
                     "stratford_share_of_extra_passengers":
                         round(extra[HUB] / extra[extra > 0].sum(), 2) if extra[HUB] > 0 else np.nan})
    red = pd.DataFrame(rows)
    red.to_csv(DATA / "part6_redistribution_test.csv", index=False)
    print(f"Event days tested: {len(red)}; redistribution supported on "
          f"{red['supports_redistribution'].sum()} ({red['supports_redistribution'].mean():.0%})")
    print("Stratford's median share of all extra passengers on event days:",
          red["stratford_share_of_extra_passengers"].median(), "\n")

    # 3. Expected alerts for future days
    match_2026 = [d for d in event_days if d.year == 2026 and d <= last]
    match_ratio = ratio.loc[match_2026].median()
    fc = pd.read_csv(DATA / "part5_forecast_2026_2027.csv", parse_dates=["date"])
    fc["event_day"] = fc["date"].isin(event_days)
    fc["expected_ratio"] = np.where(fc["event_day"], fc["station"].map(match_ratio),
                                    fc["forecast"] / fc["usual_level"]).round(2)
    fc["expected_footfall"] = np.where(fc["event_day"],
                                       (fc["usual_level"] * fc["expected_ratio"]).round(),
                                       fc["forecast"])
    fc["alert"] = fc["expected_ratio"].map(level)
    fc.loc[~fc["event_day"] & (fc["days_ahead"] > 14), "alert"] = "not forecast"
    fc.to_csv(DATA / "part6_alerts_2026_2027.csv", index=False)
    print("Median ratio on 2026 match days (used for future match days):\n", match_ratio.round(2))

    # Figure: ratio on every past match day, by station, against the alert bands
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    lower = 0
    for upper, name in LEVELS:
        ax.axhspan(lower, min(upper, 4), color=COLOURS[name], alpha=0.12, lw=0)
        lower = upper
    rng = np.random.default_rng(0)
    order = [HUB] + [s for s in step7.STATIONS if s != HUB]
    for i, s in enumerate(order):
        v = hist[(hist["station"] == s) & hist["event_day"]]["ratio"].clip(upper=4)
        ax.scatter(i + rng.uniform(-0.15, 0.15, len(v)), v, s=10, color=TEXT, alpha=0.55, lw=0)
        ax.plot([i - 0.25, i + 0.25], [v.median()] * 2, color=TEXT, lw=2)
    ax.set_xticks(range(len(order)), [s.replace(" ", "\n", 1) for s in order], fontsize=8)
    ax.set_ylim(0, 4)
    ax.set_ylabel("Footfall ÷ usual level for that weekday", fontsize=8, color=MUTED)
    for y, name in [(1.0, "green"), (1.35, "yellow"), (1.75, "orange"), (2.6, "red")]:
        ax.text(len(order) - 0.45, y, name, fontsize=8, color=MUTED, va="center")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_title("On match and event days, the small stations reach orange and red;\n"
                 "Stratford stays green or yellow", loc="left", fontsize=11, color=TEXT)
    fig.text(0.01, 0.01, "Each dot = one day in the event calendar (mostly West Ham home matches), 2023 and 2025-2026; "
             "line = median. Values above 4 shown at 4. Source: TfL station footfall; event calendar. "
             "Powered by TfL Open Data.", fontsize=6.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIGURES / "part6_match_day_alerts.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
