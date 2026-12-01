# When Does Concentration Become Pressure?
### Urban Mobility and Quality of Life in London: the case of Stratford

## The question

New transport links and new destinations attract people. But when demand grows faster than stations and trains can handle, travel gets worse, and the pressure may move to nearby places.

We first look at London as a whole, then test the idea at **Stratford** in east London, where new rail links, Westfield, the 2012 Olympics and London Stadium have brought large numbers of people to one area.

## The story

| Part | Question | Hypothesis | Status |
|---|---|---|---|
| 0. London overview | Where in London has demand grown, and how has it changed? | Context | First result |
| 1. Concentration | How did use of Stratford grow, and when? | H1 | First result |
| 2. Everyday pressure | How has demand changed at Stratford and four nearby stations? | H1, H2 | First result |
| 3. Travel experience | What does peak-hour crowding feel like on board? | H2 | First result |
| 4. Redistribution | On event days, does pressure move to smaller stations? | H3, H4 | First result |
| 5. Forecasting | Can past days predict the next ones? | Context | First result |
| 6. Match-day alerts | Which stations come under pressure on match days? | H3, H4 | First result |

### Part 0: London overview

**London as a whole.** Across all Underground stations, typical-weekday entries + exits grew by 22% between 2007 and 2017. More recently, weekday entries + exits across the whole network fell to 25% of the 2019 level in 2020 and reached 91% by 2025. Change was uneven across London: in 2025, Zones 1 and 2 were furthest below 2019 (0.89 and 0.86), while Zones 5–6 were above it (1.10).

![London-wide weekday demand by fare zone compared with 2019](figures/part0a_london_by_zone.png)

**Where growth concentrated.** Growth was not spread evenly between stations either. Of 238 Underground stations, Stratford had both the largest increase in typical-weekday entries + exits between 2007 and 2017 (+101,000) and the largest growth rate (×2.29, against 22% for London). This is why we look at Stratford in detail in Parts 1–4.

![The ten Underground stations with the largest growth, 2007–2017](figures/part0b_station_growth.png)

### Part 1: Concentration

Typical-day use of Stratford Underground station, London's fastest-growing, more than doubled between 2007 and 2017. The largest jump came between 2010 and 2011, the year Westfield Stratford City opened.

![Stratford Underground station entries and exits, 2007–2017](figures/part1_stratford_growth.png)

### Part 2: Everyday pressure

On a typical day in 2025, Stratford is still below its 2019 level (about 0.7–0.9×), while Hackney Wick is well above (1.4–1.8×). Pudding Mill Lane jumps from 2022, but the cause still needs checking (see `docs/data.md`).

![Typical-day demand at five stations compared with 2019](figures/part2_station_trends.png)

The same data on a map, year by year (circle colour = compared with 2019, circle size = number of people). An interactive version, where you can choose the year and day type, is in [`docs/part2_map.html`](docs/part2_map.html) (download it and open it in a browser).

![Animated map of the five stations, 2018–2025](figures/part2_map.gif)

### Part 3: Travel experience

On a typical 2025 weekday between 08:00 and 09:00, Central line and Elizabeth line trains leaving Stratford for central London run with all seats taken. Using a recent London crowding valuation (Yap, Wong & Cats 2023), a 10-minute ride feels like about 16 minutes on the Central line and about 24 minutes on the Elizabeth line, against 10–11.5 minutes off-peak. With the average of earlier studies, the figures are about 13 and 17 minutes. The Jubilee line starts at Stratford and has seats available on average.

![How long a 10-minute ride leaving Stratford feels, 2025](figures/part3_train_crowding.png)

### Part 4: Redistribution

On the 15 days of 2025 when a nearby station was busiest compared with usual, the nearby station reached 1.8–5.6× its usual level, while Stratford rose to only 1.0–1.5×. The most extreme day was Sunday 18 May, the day of the Hackney Half Marathon: Hackney Wick had 5.6× its usual Sunday use. In absolute numbers, though, Stratford still took more extra people that day (about 51,000 against 39,000 at Hackney Wick).

![Stratford compared with the busiest nearby station on the 15 busiest days of 2025](figures/part4_busiest_days.png)

### Part 5: Forecasting

We trained three kinds of neural network (RNN, LSTM, GRU) to predict each station's footfall for the next day from the previous days, and tried 162 settings per station. On July–November 2026, which the models had not seen, the best model at each station was 10–26% more accurate than repeating last week. Errors were about 6% at Stratford and Stratford International, and 15–22% at the three small stations. Forecasts to the end of 2027 repeat the recent weekly pattern and are reliable for about two weeks. Details: [`docs/forecasting.md`](docs/forecasting.md).

![Daily footfall and forecast to the end of 2027, five stations](figures/part5_forecast.png)

### Part 6: Match-day alerts

We marked every day green, yellow, orange or red by how far footfall was above the usual level (below 1.2×, 1.2–1.5×, 1.5–2×, 2× or more). On West Ham home match days, Stratford High Street and Pudding Mill Lane usually reach orange or red, while Stratford stays green or yellow. Every scheduled home match to May 2027 is expected to be orange at those two stations. On all 66 event days we could test, a nearby station rose more than Stratford, which supports H3, but Stratford still took about 80% of the extra passengers.

![Footfall compared with usual on match and event days, five stations](figures/part6_match_day_alerts.png)

## Hypotheses

- **H1 — Concentration:** Improved access or new facilities are associated with increased local flows.
- **H2 — Pressure turning point:** Once seats are full, crowding makes travel feel sharply worse.
- **H3 — Redistribution:** When the hub is under pressure, demand shifts to nearby stations.
- **H4 — Management spillovers:** Crowd management at the hub may relieve it while increasing pressure elsewhere.

## What others have found

Growth around new rail links (H1) and the cost of crowding once seats are full (H2) are well studied, including in London. Event-day studies look at the stations closest to a venue, but we found no study that measures how crowd control at a hub pushes people to nearby stations (H4). This is our clearest contribution. Details: [`docs/literature_review.md`](docs/literature_review.md).

## Repository guide

| Folder / file | What it contains |
|---|---|
| [`docs/research_design.md`](docs/research_design.md) | Research question, case selection, methods and limitations |
| [`docs/data.md`](docs/data.md) | Data sources and licences, how the data are processed, and what each table contains |
| [`docs/forecasting.md`](docs/forecasting.md) | Parts 5 and 6 step by step: models, results, alerts |
| [`docs/literature_review.md`](docs/literature_review.md) | What others have found, and what is new here |
| [`docs/data_fairness.md`](docs/data_fairness.md) | Which data are reliable or biased, and who our recommendations help |
| [`data/README.md`](data/README.md) | How to get the data and run the scripts |
| `src/` | Nine scripts, run in order: `1_clean_numbat.py` … `6_make_map.py`, then `7_forecast_models.py`, `8_forecast_2027.py`, `9_match_day_alerts.py` (`recurrent.py` holds the neural networks) |
| `data/events_calendar.csv` | Events near the Park: West Ham home matches 2023–2027, plus concerts and races in 2025 |
| `figures/` | Figures used in this README and the presentation |

## Responsible data analysis

- The crowding valuation in Part 3 comes from a published study; we apply it, we do not re-estimate it (see `docs/data.md`, section 5).
- Passenger counts are not direct measures of well-being, crowd density or safety.
- NUMBAT data are modelled typical days, averaged across all trains in each period.
- Thresholds used in the analysis are analytical choices, not safety limits.
- Patterns in time are associations, not proof of cause.
- Tap counts miss some people (e.g. children under 11 travelling free), and small stations have more missing days, so pressure there may be higher than shown. Forecasts are less accurate at the small stations.
- The people our data see least live near the small stations, in some of London's most deprived areas. Recommendations for Stratford alone could move pressure onto them. See [`docs/data_fairness.md`](docs/data_fairness.md).

## Data attribution

Powered by TfL Open Data. Contains public sector information licensed under the Open Government Licence v2.0.
