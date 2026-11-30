# Ride report: run_20261116T145156_livetest

## Overall riding quality: **10.0 / 10** (PARTIAL: only 2 of 5 categories could be measured)

Started 14:52:00 IST on 2026-11-16, duration 1.3 min, about 0.0 km, top speed 1 km/h, video used for event recognition: no.

Base score (weighted average of the categories): **10.0**. No harsh or critical moments, no penalty.

> Gaps to people/vehicles were not measured (no video, no camera sync or no ultralytics).

## Critical and harsh moments: 0 critical, 0 harsh (0.0 per km)

None.

## Events detected

| event | count |
|---|---|
| stop | 1 |
| left turn | 0 |
| right turn | 0 |
| U-turn | 0 |
| speed breaker | 0 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 14:52:00 | 74.0 s | -1.4 s | hardest slow-down 0.00 g (10.0); hardest acceleration after a stop 0.00 g (10.0) |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 | n/a | no such events | | | |
| braking | 0.25 | **10.0** | hardest slow-down (braking peak) (1) | 0.00 / 0.00 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **10.0** | hardest acceleration after a stop (1) | 0.00 / 0.00 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| turns | 0.20 | n/a | no such events | | | |
| speed_breakers | 0.15 | n/a | no such events | | | |

## Tips

- No category scored below 5 and no critical moments.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
