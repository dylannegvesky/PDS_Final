# Final Presentation Outline

*Draft as of 2026-11-28. Slides due to Prof. Wang Dec 1 (presenting Dec 3). 8 minutes + Q&A.*

How to read this:
- **On slide** is the only text that goes on the slide.
- **Notes** are the speaker notes.
- `[X]` marks a number or figure we still need from the EDA and modeling notebooks. The list of what's needed is at the end.

Design rules:
- Plain background, one font, one accent color (used only to highlight, e.g. the best number in a table).
- No subtitles, icons or decorative boxes.
- Each title states the takeaway.
- At most 4 short bullets, or one figure/table with up to 2 lines of text.

---

## 0 · Title

**On slide**
- AIRcap: Predicting Hourly Airport Over-Capacity from Weather, Runways and Schedules
- Dylan Negvesky, Victor Liu, Luca Santilli · CIS 5930 · Fall 2026

---

## 1 · Problem & motivation (Speaker A, ~45 s)

**Title:** Weather and runways are why airports run out of capacity

**On slide**
- ~1 in 5 US flights arrived late in 2024¹
- 68% of delays at the 30 busiest US airports: weather (47.6%) or runway (20.5%) constraints, FY2024²
- $33B per year: the cost of delays to airlines, passengers and the economy³
- Our three hubs, EWR, ORD and SFO: 29% of those delays and 37% of all ground delay programs in FY2024²

> Given conditions now, will an airport be over capacity 1, 3 or 6 hours from now, and does one approach work at airports with different runways and weather?

Footnote (small):
1. BTS Air Travel Consumer Report, full-year 2024 (78.1% on-time)
2. FAA, *Air Traffic by the Numbers FY2024*, pp. 17, 18, 26 (OPSNET)
3. FAA/NEXTOR 2019 estimate, via Airlines for America

**Notes**
In 2024 only 78% of US flights arrived on time. At the 30 busiest US airports, the FAA blames about two thirds of delays on weather or runway constraints. Delays cost the US around 33 billion dollars a year.

These delays happen when demand at an airport exceeds what its runways can handle in that hour. That's what we predict.

In our proposal we looked at one airline at one airport, at a daily level. We've broadened that in two ways:
- We now use all reporting airlines at three hubs: Newark, Chicago O'Hare and San Francisco. Together they account for almost 30% of the delays at those 30 airports, and more than a third of the FAA's ground delay programs.
- We moved to hourly predictions, because capacity problems build and clear within hours, and a daily total hides them.

The task is a yes/no warning 1, 3 and 6 hours ahead.

*FAA FY2024 numbers per airport* (*Air Traffic by the Numbers FY2024*; Core 30 = the FAA's 30 busiest airports):

| | NAS delays ≥15 min (rank among Core 30) | Ground delay programs | Ground stops |
|---|---|---|---|
| SFO | 28,781 (#1) | 201 (#1, 26% of all) | 55 |
| ORD | 11,959 (#4) | 27 | 85 |
| EWR | 8,784 (#7) | 58 | 112 (#2) |
| All Core 30 airports | 173,207 | 765 | 1,439 |

- Cause shares across Core 30 airports, FY2024: weather 47.6%, volume 25.2%, runway 20.5%, other 6.0%, equipment 0.7%. In FY2023: weather 62.0%, runway 15.2%.
- The three airports are constrained in different ways. SFO is dominated by ground delay programs, which are planned arrival-rate cuts, typically for low cloud. EWR leads in ground stops, which are sudden holds. This can also support slide 3.
- ORD has one of the two highest called capacities in the US (over 200 operations per hour), together with ATL.

*Other backup facts for Q&A:*
- FAA NextGen FAQ: weather caused 74% of system-impacting delays from Jun 2017 to May 2023.
- A 2024 study counted 1,210 ground delay programs at 33 US airports in 2019, averaging 35 minutes of extra delay per affected flight (arXiv 2405.11211).

---

## 2 · Data (Speaker A, ~1 min 15 s)

**Title:** Three public sources, joined into one row per airport-hour

**On slide**
- Pipeline, one left-to-right line: **BTS flights** + **NOAA hourly weather** + **FAA runway layout** → hourly demand, throughput, weather, usable runways → features at hour *t*, label at *t*+1/3/6

| | EWR | ORD | SFO |
|---|---|---|---|
| Flights (Jan 2023–Sep 2026) | 956,449 | `[X]` | `[X]` |
| Airport-hours modeled | 30,034 | `[X]` | `[X]` |
| Runway ends | 6 | `[X]` | `[X]` |
| Over-capacity rate | 16.8% | `[X]` | `[X]` |

- Train 2023–2025; test Jan–Sep 2026, held out until the end
- Label: ≥25% of arrivals delayed 15+ min by airspace/weather, **or** ≥3 airspace/weather cancellations

**Notes**
We use three public sources:
- **BTS on-time flight records.** They give scheduled demand, actual takeoffs and landings, delays with their causes, and cancellations.
- **NOAA hourly weather** at each airport: wind, visibility, cloud ceiling, precipitation and thunderstorms.
- **The FAA's runway database.** It gives every runway's compass heading and whether it has an instrument landing system.

The pipeline converts every flight time to UTC and counts flights per hour. It also computes how many runways are usable given that hour's wind. The result is one row per airport-hour, with about 90 features describing the current hour and a label 1, 3 or 6 hours later.

Capacity is never published hour by hour, so the label marks hours that show the symptoms of it being exceeded: many arrivals delayed by the airspace system or weather, or weather cancellations. The same rule applies at every airport.

Two safeguards:
- An automated leakage check confirms no feature uses information from after hour *t*.
- We hold out 2026 entirely and test on it only once, at the end.

---

## 3 · Data analysis (Speaker B, ~1 min) · *placeholder*

**Title (draft):** Over-capacity hours are real capacity loss: they come in streaks and have different causes at each airport

**On slide:** three small figures side by side, one caption line each:
1. **Label check:** labeled vs. unlabeled hours, side-by-side bars per airport: taxi-out excess, share of delay from the airspace system, throughput at the same demand. EWR so far: 12.2 vs 1.0 min; 63% vs 17%; ~10% fewer flights.
2. **Streaks:** P(over capacity next hour | now over capacity) vs. P(… | now fine), per airport. EWR: 3 of 4 over-capacity hours follow another one.
3. **Different causes:** share of over-capacity hours with low ceiling/visibility, thunderstorms or strong crosswind, stacked bar per airport. `[X]`

**Notes (draft)**
First we checked that the label measures capacity loss, using measures the label doesn't use:
- Taxi-out times jump about 12 minutes.
- Most delay is blamed on the airspace system rather than the airlines.
- The airport moves about 10% fewer flights than in other hours with the same demand.
- `[X: does the same hold at ORD and SFO?]`

Second, disruptions come in streaks. Simply repeating the current hour is right about 92% of the time at Newark. So persistence is one of our baselines, and we also score the hours where the airport is currently fine and trouble is about to start.

Third, the cause differs by airport `[X: e.g. SFO mostly low ceilings, ORD storms and wind]`. That's why we built runway-wind and ceiling features, and why we train a model for each airport.

---

## 4 · Method (Speaker B, ~1 min)

**Title:** One public-data pipeline that turns any airport's runways and weather into a capacity warning

**On slide**
- Simple diagram: feature groups → gradient-boosted classifier (one per airport and horizon) → probability of over-capacity
- Feature groups: current operations · current weather · usable runways given wind · upcoming schedule vs. recent capacity · calendar
- What's new:
  - A capacity label built only from public data, then checked against independent measures
  - Usable-runway features computed from runway headings × wind, for any airport layout
  - Demand compared with each airport's own recent capacity, so airports of different size are comparable

**Notes**
Earlier work on airport capacity prediction relies on FAA capacity rates, which require an FAA data account, or on the FAA's own internal tools. We use only public data.

For each hour, we compute the crosswind and tailwind on every runway end and count how many are usable. This works for any airport, because the runway headings come from the FAA database.

We compare upcoming scheduled demand with the throughput the airport actually achieved over the past 28 days. That automatically adjusts for runway closures or FAA caps.

The model is gradient boosting, trained separately for each airport and each horizon. We chose it because weather effects have thresholds, and boosting picks those up without us hand-coding them. `[X: confirm final model, XGBoost or LightGBM]`

---

## 5 · Evaluation setup (Speaker B, ~45 s)

**Title:** Five models, one time-based split, judged mainly on new disruptions

**On slide**
- **Baselines:** persistence (repeat current hour) · schedule + calendar logistic regression · full logistic regression · random forest → **ours: gradient boosting**
- **Metrics:** PR-AUC, also reported as lift over each airport's base rate (primary) · ROC-AUC · F1 · 95% CIs from bootstrapping whole days
- **Settings:** all hours · new disruptions (airport currently fine) · cross-airport transfer (train on A, test on B)
- **Ablations:** remove weather · remove runway-wind · remove current operations · add perfect future weather

**Notes**
Only about one hour in six is over capacity, so accuracy would be misleading: predicting "fine" every time already gets about 84%. Our main metric is PR-AUC, which focuses on the rare positive hours. We also report it as a multiple of the base rate, so airports with different rates can be compared.

We tune on 2024 and 2025 using models trained on earlier data. Every model sees the same split and is scored the same way. The final numbers come from a single run on 2026.

For the transfer test, a model trained at one airport is applied to the other two. That shows how much of what it learns carries over.

---

## 6 · Main results (Speaker C, ~1 min 15 s) · *placeholder*

**Title (draft, verify):** Gradient boosting beats all baselines, and its lead grows the further ahead we predict

**On slide**
- Table: rows = persistence, schedule LR, full LR, random forest, gradient boosting. Columns = EWR / ORD / SFO × (t+1, t+6), cells = PR-AUC lift on 2026 test data. **Best value in each column bolded.** `[X]`
- Figure (beside or below): gradient-boosting PR-AUC lift vs. horizon (1, 3, 6), one line per airport, persistence dashed. `[X]`
- Small inset: 3×3 transfer heatmap at t+6 (train airport × test airport). `[X]`

**Notes (draft)**
Gradient boosting `[X: wins at every airport and horizon?]`.

Persistence is hard to beat one hour ahead overall, but it can't predict a disruption that hasn't started yet. On new disruptions, our model scores `[X]` times the base rate.

The gap over logistic regression comes from threshold effects: a crosswind is harmless until it passes a runway's limit.

Where it fails: one hour ahead, disruptions out of completely calm hours are close to unpredictable.

Transfer: a model trained at `[X]` keeps `[X]%` of the native model's score at other airports.

---

## 7 · Ablation (Speaker C, ~1 min) · *placeholder*

**Title (draft, verify):** Weather matters more the further ahead we predict, and which weather matters depends on the airport

**On slide**
- Grouped bar chart: change in PR-AUC when weather or runway-wind features are removed, by horizon (1, 3, 6), one panel per airport. `[X]`
- One line: a perfect weather forecast adds `[X]` on top of current weather.

**Notes (draft)**
One hour ahead, removing weather barely changes the score: by then its effect already shows up in current delays. Six hours ahead, current delays have faded, and weather adds `[X: about 14% at EWR in preliminary work]`.

Runway-wind features matter most at `[X: ORD?]`. Giving the model the actual future weather, as a stand-in for a perfect forecast, adds only `[X]`. That means current conditions carry most of the usable weather signal.

*Backup:* the conclusions hold under stricter and looser label thresholds `[X]`.

---

## 8 · Lessons learned & future work (Speaker C, ~45 s)

**Title:** Framing and labeling mattered more than the choice of model

**On slide**
- **Lessons:** switching to hourly yes/no warnings, checking the label against independent measures, and scoring new disruptions shaped our results more than the choice of model
- **Limitations:** the label is a proxy, not FAA capacity rates · BTS misses foreign, cargo and private flights · one weather station per airport · runway data is a current snapshot
- **Future work:** weather along arrival routes · real forecasts in place of observed future weather · more airports and one pooled model · sequence models

**Notes**
Our biggest lessons were about framing the problem:
- Moving from daily totals to hourly warnings changed what was predictable.
- Checking the label against measures it doesn't use is what made it trustworthy.
- Persistence looks unbeatable until you score only new disruptions.

The limitations are real:
- Our label approximates the FAA's internal capacity rates.
- BTS covers only US airlines that report delays, which matters more at international hubs like O'Hare and San Francisco.
- One weather station can't see storms along the arrival routes.

Next steps:
- Add weather stations along the main arrival routes.
- Replace the observed future weather with real forecasts.
- Extend the same pipeline to more airports.

---

## Backup slides (Q&A)
- Full label definition and the threshold sensitivity table (strict / default / loose / airspace-only)
- Feature list by group
- Runway layouts of the three airports, and how usable runways are computed from wind
- Per-airport train/test positive rates; full t+3 results
- References: Kicinger et al. 2016; Dalmau et al. 2023; Choi & Kim 2021; Zhu et al. 2022; Feng & Zhang 2024; FAA TFDM/FMDS; plus the sources from slide 1

---

## What we still need from the EDA and modeling notebooks

| Slide | Needed |
|---|---|
| 1 | Nothing required: slide 1 is complete. Optional for speaker notes: over-capacity hours per year for each airport. |
| 2 | ORD and SFO: flights, modeled hours, runway ends, positive rate |
| 3 | Per airport: label-check bars, streak probabilities, weather-cause stacked bar |
| 4 | Final model choice |
| 6 | Results table on the 2026 test set (5 models × 3 airports × t+1/t+6, PR-AUC lift, best bolded); lift vs. horizon figure; new-disruption lift; 3×3 transfer heatmap |
| 7 | Ablation bars (remove weather, remove runway-wind) × horizon × airport; perfect-forecast gain; optional label-sensitivity rerun |

Any number from `reports/initial_findings.md` that ends up on a slide must be reproduced in the final notebooks.

## Sources for slide 1
- FAA, Air Traffic by the Numbers FY2024 (local copy: air-traffic-by-the-numbers-FY2024.pdf), pp. 17 (NAS delays), 18 (delay causes), 26 (GDPs), 27 (ground stops): https://www.faa.gov/air_traffic/by_the_numbers/air-traffic-by-the-numbers-FY2024.pdf
- BTS, Air Travel Consumer Report, Dec 2024 / full-year 2024: https://www.bts.gov/newsroom/air-travel-consumer-report-december-2024-full-year-2024-numbers
- FAA, NextGen Weather Delay FAQ: https://www.faa.gov/nextgen/programs/weather/faq
- Airlines for America, U.S. passenger carrier delay costs (FAA/NEXTOR 2019): https://www.airlines.org/dataset/u-s-passenger-carrier-delay-costs
- Ground delay programs in 2019 (arXiv 2405.11211): https://arxiv.org/pdf/2405.11211
- BTS, Understanding the reporting of causes of flight delays: https://www.bts.gov/topics/airlines-and-airports/understanding-reporting-causes-flight-delays-and-cancellations
