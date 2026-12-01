# Parts 5 and 6: Forecasting and Match-Day Alerts

This page explains, step by step, how we forecast daily footfall at the five stations and how we turn the results into match-day alerts. The README gives the short version.

## In one paragraph

We trained three kinds of neural network (RNN, LSTM and GRU) to predict each station's entries + exits for the next day from the previous few days. We tried 162 settings per station and kept the one with the lowest error on the first half of 2026. On July–November 2026, which no model had seen, the best models were 10–26% more accurate than simply repeating last week (measured by RMSE). The forecasts are reliable for about two weeks ahead at the large stations, much less at the small ones. On West Ham home match days, the small stations reach "orange" or "red" alert levels while Stratford stays "green" or "yellow".

## 1. Data

| | |
|---|---|
| Input file | `footfall_daily.csv` (step 3): daily entries + exits |
| Days available | 2023 (365 days), 2025 (365), 1 January–14 November 2026 (318). 2024 was not published. |
| Stations | Stratford, Stratford International, Stratford High Street, Pudding Mill Lane, Hackney Wick (one model each) |
| Closures | Days below 25% of a station's normal level (e.g. 1 tap instead of 5,000) are treated as missing: Stratford 0, Stratford International 57, Stratford High Street 18, Pudding Mill Lane 33, Hackney Wick 9 days |

## 2. How the models were trained (step 7)

**Task.** Input: the last *W* days at one station. Output: the next day.

**Split by date, never at random.** A random split would let a model learn from days after the ones it is tested on.

| Set | Days | Used for |
|---|---|---|
| Training | 2023 and 2025 | Learning |
| Validation | 1 Jan–30 Jun 2026 | Stopping training at the right time, and choosing the settings |
| Test | 1 Jul–14 Nov 2026 | The final result, looked at once |

**Scaling.** Each station is scaled to 0–1 using the smallest and largest values in its *training* days only. Errors are then converted back to real passengers.

**Settings tried (grid search).**

| Setting | Values |
|---|---|
| Model | RNN, LSTM, GRU |
| Window *W* (days of input) | 5, 7, 14 |
| Hidden units | 8, 16, 32 |
| Learning rate | 0.001, 0.003, 0.01 |
| Layers | 1, 2 |

That is 162 settings per station, 810 models in total. Training stops when the validation error has not improved for 30 passes (at most 300).

**The three models in plain words.**
- **RNN:** reads the days one by one and keeps a running summary. Simple, but forgets older days quickly.
- **LSTM:** adds "gates" that decide what to keep, forget and output, so it remembers longer.
- **GRU:** a simpler version of the LSTM with two gates. It often works as well with fewer parameters.

The networks are written in NumPy (`src/recurrent.py`). A gradient check runs each time to confirm the training maths is correct.

## 3. Results on the test period

| Station | Best model | Window / hidden / layers / learning rate | RMSE | MAPE | "Same day last week" RMSE / MAPE |
|---|---|---|---|---|---|
| Stratford | GRU | 7 / 32 / 2 / 0.003 | 15,280 | 5.9% | 20,771 / 7.5% |
| Stratford International | GRU | 14 / 8 / 1 / 0.01 | 500 | 5.6% | 554 / 5.9% |
| Stratford High Street | LSTM | 7 / 8 / 2 / 0.01 | 377 | 15.4% | 461 / 15.7% |
| Pudding Mill Lane | RNN | 14 / 16 / 1 / 0.003 | 1,639 | 22.0% | 1,958 / 20.4% |
| Hackney Wick | GRU | 7 / 8 / 1 / 0.01 | 2,824 | 17.3% | 3,137 / 16.2% |

*RMSE: typical error in passengers per day, with large errors counted more. MAPE: average error as a percentage of the real value.*

**What this shows**
1. The best network beats "same day last week" at every station by RMSE (by 10–26%). By MAPE it is worse at Pudding Mill Lane and Hackney Wick: the networks are better on unusual days but not on ordinary ones.
2. **A 5-day window never won.** Footfall repeats every 7 days, and 5 days cannot see the same weekday last week.
3. The three models are close (usually within 1–5% of each other). GRU was best at 3 stations.
4. Errors are about 6% at the two large stations and 15–22% at the three small ones.

All 810 results are in `part5_grid_results.csv`.

## 4. Forecast to the end of 2027 (step 8)

The models predict one day at a time, so to go further each forecast is fed back in as the next input. To see how fast errors build up, we forecast the whole test period this way without showing the model any real values:

| Station | 1–7 days | 8–14 days | 15–28 days | 29–60 days | 61+ days |
|---|---|---|---|---|---|
| Stratford | 14.5% | 7.7% | 7.4% | 13.9% | 8.5% |
| Stratford International | 6.7% | 6.7% | 4.3% | 6.0% | 6.7% |
| Stratford High Street | 16.3% | 20.9% | 11.2% | 30.2% | 20.1% |
| Pudding Mill Lane | 24.9% | 18.5% | 12.5% | 19.8% | 29.7% |
| Hackney Wick | 17.5% | 19.6% | 29.8% | 40.7% | 30.0% |

**How to read the 2027 forecast:** it repeats the recent weekly pattern. It does not know about holidays, events or long-term growth. At Hackney Wick the forecast flattens into a straight line after a few weeks, so it should not be used beyond about two weeks.

## 5. Match-day alerts and redistribution (step 9)

**Event calendar.** `data/events_calendar.csv` has 87 events. 82 are West Ham home matches at London Stadium, taken from Wikipedia season pages: 26 in 2023, 40 between January 2025 and 14 November 2026, and 16 after the last day of footfall data (to May 2027, most of them scheduled). The team added the other five for 2025 (the Hackney Half Marathon, Sam Fender and Iron Maiden concerts at London Stadium, the Supertri triathlon, and the ABBA Voyage anniversary) and the opponents and sources for several 2025 matches. The opponent is still missing for 27 matches. We checked the dates against footfall: on non-event days, the three stations nearest the stadium almost never reach 1.5× their usual level, while on match days they usually do.

**Alert levels.** Ratio = footfall ÷ usual level for that weekday (median of the previous 8 weeks).

| Level | Ratio | Meaning |
|---|---|---|
| Green | below 1.2 | Normal |
| Yellow | 1.2–1.5 | Busier than usual |
| Orange | 1.5–2.0 | Pressure day |
| Red | 2.0 or more | Severe |

**Event days so far (number of days: green / yellow / orange / red)**

| Station | Event days | Median ratio on 2026 match days |
|---|---|---|
| Stratford | 24 / 40 / 2 / 0 | 1.19 |
| Stratford International | 47 / 13 / 0 / 0 | 1.11 |
| Stratford High Street | 7 / 16 / 25 / 12 | 1.68 |
| Pudding Mill Lane | 4 / 25 / 22 / 10 | 1.55 |
| Hackney Wick | 15 / 28 / 17 / 4 | 1.41 |

**Upcoming matches.** Using each station's median ratio on 2026 match days, every scheduled home match to May 2027 is expected to be **orange** at Stratford High Street and Pudding Mill Lane, yellow at Hackney Wick, and green at Stratford and Stratford International. Days without an event get an alert only up to 14 days ahead.

**Redistribution test.** On all 66 event days we could test, at least one nearby station rose more (as a ratio) than Stratford, so our test supports redistribution. Two cautions:
1. These stations are within walking distance of the stadium, so they may simply serve fans directly rather than take people diverted from Stratford.
2. In absolute numbers, Stratford still took about 80% of all extra passengers on a typical event day.

Telling these apart would need match days when Stratford was restricted or closed, which we do not have.

**Gaps.** Some days without a listed event are also pressure days (for example 24–25 June 2023), which suggests events not yet in the calendar, especially in 2023 (baseball, concerts, athletics). Two rows the team started (29 December and 7 July 2025) have only a date and were left out until they are completed. On two match days (13 September and 2 November 2025) the small stations were unusually *quiet*, possibly because of DLR closures; this needs checking.

## 6. Outputs

| File | Content |
|---|---|
| `part5_grid_results.csv` | All 810 trained models: settings, validation and test errors |
| `part5_baselines.csv` | Errors of "yesterday" and "same day last week" |
| `part5_best_models.csv` | The chosen model for each station |
| `part5_recursive_check.csv` | Forecast error by distance ahead |
| `part5_forecast_2026_2027.csv` | Daily forecasts, 15 Nov 2026–31 Dec 2027 |
| `part6_alerts_history.csv` | Every real station-day: ratio, extra passengers, alert level |
| `part6_redistribution_test.csv` | One row per past match day |
| `part6_alerts_2026_2027.csv` | Expected alert level for each future day |
| `figures/part5_forecast.png`, `figures/part6_match_day_alerts.png` | Figures used in the README |
