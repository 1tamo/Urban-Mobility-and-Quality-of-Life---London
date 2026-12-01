# Research Design

**Project:** When Does Concentration Become Pressure? Urban Mobility and Quality of Life in London

**Status:** Main case selected (Stratford); analysis in progress
**Version:** 0.4
**Draft Date:** 2 December 2026
**Initial Document Author:** 1tamo

---

## 1. Main Research Question

Transport accessibility and urban development attract people, but are the benefits of growing activity limited by infrastructure capacity?

When local pressures rise, how do flows redistribute, and do urban management measures alleviate pressure or transfer it to surrounding areas?

## 2. Background and Proposed Conceptual Model

New facilities, transport connections, and employment or commercial opportunities may attract people to an area.

Increased activity may then support further business and service development, reinforcing its attractiveness. However, when demand outgrows the capacity of infrastructure and public space, crowding, delays and travel difficulties may reduce these benefits and encourage some people to adjust their journeys.

### Proposed Conceptual Framework

**Improved access and opportunities → Concentration of people → Rising capacity pressure → Worsening travel experience → Redistribution across times, routes or destinations**

This framework is a hypothesis to be tested, not an assumed explanation.

## 3. Research Hypotheses

### H1 — Concentration

Improved transport accessibility or new facilities are associated with increased local flows.

### H2 — A Pressure Turning Point

The relationship between flows and travel experience may be nonlinear. Once seats are full, each additional passenger adds standing density, and the perceived cost of travel rises more sharply.

How we treat H2: we do not test the turning point ourselves. Yap, Wong & Cats (2023) found, using observed route choices on the London Underground, that crowding costs start once seats are full and then rise roughly linearly with standing density. Our contribution is to show where Stratford stands relative to that point: in the morning peak, Central line and Elizabeth line trains leaving Stratford are past it; off-peak trains and the Jubilee line are not. Part 3's figure applies the published formula, so it illustrates the turning point rather than proving it.

### H3 — Redistribution

When a hub is under pressure (for example on event days), some demand may shift to nearby alternative stations.

### H4 — Management Spillovers

Crowd-management measures at a hub (for example queuing, holding passengers or closing an entrance) may relieve that hub while increasing pressure at surrounding stations.

## 4. Research Scope

### 4.1 Main Case: Stratford and the Queen Elizabeth Olympic Park area

Selected on 22 November 2026 after team discussion. Stratford allows all four hypotheses to be examined in one place:

| Hypothesis | How it appears at Stratford |
|---|---|
| H1 | Long-term growth in station use alongside new transport links and facilities (2009–2016) |
| H2 | Peak-hour trains leaving Stratford run with all seats taken and many passengers standing |
| H3 | On event days at London Stadium, demand rises at smaller stations around the Park |
| H4 | Event-day crowd management at Stratford station may push passengers towards those smaller stations |

**Study stations**

| Station | Main mode(s) | Notes |
|---|---|---|
| Stratford | LU (Central, Jubilee), Elizabeth line, LO, DLR, National Rail | Hub |
| Stratford International | DLR, HS1 (Southeastern) | |
| Stratford High Street | DLR | |
| Pudding Mill Lane | DLR | Closest DLR station to London Stadium |
| Hackney Wick | LO | |

Coverage of each station in each dataset must be confirmed before analysis (see section 8).

**Timeline of access and opportunity changes** (to be verified against primary sources before use in figures)

| Year | Change | Type |
|---|---|---|
| 2009 | Domestic high-speed (HS1) services start calling at Stratford International | Access |
| 2011 | Westfield Stratford City opens; Stratford City bus station opens | Opportunity / Access |
| 2012 | London Olympic and Paralympic Games | Opportunity |
| 2016 | London Stadium becomes West Ham United's home ground | Opportunity |

### 4.2 Case considered and set aside: Camden High Street pedestrianisation

Camden High Street was proposed on 17 November 2026 as a case for H4. The trial began on 3 May 2025 and the scheme was made permanent on 27 October 2026 (Camden Council).

It is no longer the main case, for these reasons:

- The intervention affects street footfall, but our data measure station demand. Station demand is not street footfall.
- Only one before (NUMBAT 2024) and one after (NUMBAT 2025) typical-day observation are available.
- It does not connect to the Stratford story.

If time allows, a short before-and-after comparison of Camden Town against nearby stations may be reported in an appendix. A result that does not support H4 would still be reported.

## 5. Data and Methods

The analysis is organised as a story in seven parts (0–6). Each part answers one question with one main figure.

| Part | Question | Data | Main figure | Hypothesis |
|---|---|---|---|---|
| 0. London overview | Where in London has demand grown, and how has it changed? Why Stratford? | Entry/exit counts 2007–2017 (all Underground stations); NUMBAT 2018–2025 (all stations) | Demand by fare zone vs 2019; then the top 10 growth stations, leading to Stratford | Context |
| 1. Concentration | Why Stratford? How did use grow? | LU station entry/exit counts 2007–2017 (Stratford only) | Line chart by day type, annotated with the timeline in 4.1 | H1 |
| 2. Everyday pressure | Is pressure rising across the five stations? | NUMBAT typical-day outputs 2018–2025 | Heatmap: station × year, one panel each for weekday, Saturday and Sunday | H1, H2 |
| 3. Travel experience | What does that pressure feel like on board? | NUMBAT 2025 link loads and frequencies; TfL rolling stock data; crowding valuation (Yap, Wong & Cats, 2023) | Peak vs off-peak perceived journey time by line | H2 |
| 4. Redistribution | On event days, where does the pressure go? | TfL Network Demand station footfall (daily); event calendar | Daily demand relative to each station's median, event days marked | H3, H4 |
| 5. Forecasting | Can past days predict the next ones? | Station footfall (daily), 2023, 2025–2026 | Real footfall and forecast to the end of 2027, per station | Context |
| 6. Match-day alerts | Which stations come under pressure on match days, and does pressure move to nearby stations? | Station footfall (daily); event calendar | Ratio to usual on every event day, against four alert levels | H3, H4 |

### 5.1 Pressure index (Part 4)

Physical station capacity is not published in a usable form, so pressure is measured relative to each station's own normal level:

> pressure index = daily entries and exits ÷ median daily entries and exits for the same station and the same day of the week, over the same year

Working thresholds: an index of 1.5 or more is **elevated**, and 2.0 or more is **extreme**. These are analytical choices, not safety limits. Results will be checked with other thresholds.

Both the relative increase (index) and the absolute increase (extra passengers) are reported. A hub can show a small relative increase while still handling the largest number of extra people.

### 5.2 Perceived journey time (Part 3)

> perceived time = in-vehicle time × (1 + 0.42 × standing passengers per m²)

Standing density = (average passengers per train − seats) ÷ standing area, set to zero when seats are not full. Passengers per train are calculated per hour, because 15-minute values jump with the timing of trains (see `docs/data.md`, section 3). The 0.42 coefficient comes from Yap, Wong & Cats (2023), estimated from 20,970 observed route choices on the Central and Victoria lines in June 2022 (t = 2.21). Observed standing densities in that study did not exceed 3 per m², so the Elizabeth line value (3.24) is a slight extrapolation. As a sensitivity check, Part 3 also reports results with 0.22 (the average of pre-2020 studies quoted in the same paper) and with the approximate 95% interval of 0.42 (0.05–0.79).

### 5.3 Forecasting (Part 5)

- **Task:** one model per station. Input: entries + exits on the last *W* days. Output: the next day.
- **Data split by date:** training 2023 and 2025; validation 1 January–30 June 2026; test 1 July–14 November 2026, used once. No random split, so no model learns from later days.
- **Pre-processing:** each station scaled to 0–1 with its training days only; days below 25% of the station's normal level are treated as closures (missing).
- **Models and grid search:** RNN, LSTM and GRU; window 5/7/14 days, 8/16/32 hidden units, learning rate 0.001/0.003/0.01, 1 or 2 layers (162 settings per station); early stopping on validation MSE. The setting with the lowest validation MSE is kept.
- **Evaluation:** MSE, RMSE, MAE and MAPE in real passengers, compared with "yesterday" and "same day last week".
- **Beyond one day:** each forecast is fed back in as input. How fast errors grow is measured on the test period. Forecasts to the end of 2027 repeat recent weekly patterns and do not include events, holidays or growth.

Details and results: [`forecasting.md`](forecasting.md).

### 5.4 Match-day alerts and the redistribution test (Part 6)

- **Ratio to usual:** footfall ÷ median of the same weekday over the previous 8 weeks (earlier days only). Part 4 instead uses the median of the whole year, which is fine for describing 2025 but would use later days in a forecast.
- **Alert levels:** green below 1.2, yellow 1.2–1.5, orange 1.5–2.0 (pressure day), red 2.0 or more. Analytical choices, not safety limits.
- **Redistribution test (H3):** on an event day, supported if at least one nearby station's ratio is higher than Stratford's. Reported with Stratford's share of extra passengers, because a small station rises faster as a ratio. This test cannot separate redistribution from stations simply being close to the stadium (H4 would need days when Stratford was restricted).
- **Future match days:** expected ratio = each station's median ratio on 2026 match days.

### 5.5 Optional scenario

If time allows, a simple, clearly labelled scenario: if one station's event-day excess demand were redistributed to the others in proportion to their normal share, which stations would pass the thresholds in 5.1? This is a what-if calculation, not a forecast.

## 6. Quality of Life and Responsible Data Analysis

- **Observed flows are not direct measures of well-being.** Passenger counts cannot establish subjective experience, crowd density at a given moment, or safety risk.
- **NUMBAT is modelled, not observed.** It describes a typical day and averages across all trains in each period. Individual trains and areas near doors are more crowded.
- **Statistical thresholds are not physical capacity limits.**
- **Association does not establish causation.** The timeline in 4.1 shows coincidence in time, not cause.
- **2020 and 2021 show much lower demand than other years**; trends are compared with 2019.
- Evidence on residents' wider quality of life is mostly qualitative or not specific to Stratford, and is used as supporting context only.
- **The data are not equally fair to everyone.** Tap counts miss some people (e.g. children under 11 travelling free), small stations have more missing days, and forecasts are less accurate there. See [`data_fairness.md`](data_fairness.md).

What has and has not been studied before, for each hypothesis, is in [`literature_review.md`](literature_review.md).

## 7. Expected Outcomes

The project aims to evaluate how far the evidence at Stratford supports the concentration–pressure–redistribution framework. An absence of clear patterns, or evidence against a hypothesis, will also be reported as a finding.

## 8. Open Decisions

Done (22 November 2026):
- All five study stations appear in NUMBAT 2018–2025 and in the station footfall files.
- The Part 2 heatmap uses whole-day totals, compared with 2019. Tables by time band are also available.
- NUMBAT 2016–2017 are not used: 2018–2025 already cover the years before and after 2020–2021.

Done (2 December 2026):
- Event calendar: 82 West Ham home matches (2023 to May 2027) checked against footfall, plus five 2025 events added by the team.
- Forecasting models (Part 5), match-day alerts and redistribution test (Part 6), literature review and data fairness section.

Still open:
- Add other events, especially in 2023 (concerts, baseball, athletics), and complete the two calendar rows that only have a date.
- Add "event tomorrow" as a model input, so alerts can be predicted by the model.
- Separate redistribution from proximity, e.g. by finding match days when Stratford was restricted or closed.
- Check the two match days (13 September and 2 November 2025) when the small stations were unusually quiet.
- Find out why Pudding Mill Lane demand jumps from 2022 in NUMBAT (real change, or a change in how TfL models the station?).
- Verify the Elizabeth line standing area, currently estimated from published standing capacity.

## 9. Revision History

Substantive changes are also recorded in the Git history.

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-02 | Initial draft |
| 0.1 (GitHub) | 2026-11-16 | Added to the repository |
| 0.2 | 2026-11-17 | Added candidate case: Camden High Street pedestrianisation |
| 0.3 | 2026-11-22 | Stratford selected as main case; Camden set aside; analysis organised as a four-part story; pressure index and perceived time defined; first results for all four parts |
| 0.4 | 2026-12-02 | Added Part 5 (RNN/LSTM/GRU forecasting) and Part 6 (match-day alerts, redistribution test); event calendar completed for football; links to literature review and data fairness |

---

**Keywords:** Urban mobility; Transport accessibility; Capacity pressure; Quality of life; Flow redistribution; Spatial spillover effects.
