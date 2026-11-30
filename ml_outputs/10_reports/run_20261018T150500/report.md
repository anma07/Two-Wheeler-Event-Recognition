# Ride report: run_20261018T150500

## Overall riding quality: **9.5 / 10** (PARTIAL: only 2 of 5 categories could be measured)

Started 15:29:47 IST on 2026-10-18, duration 3.4 min, about 0.7 km, top speed 26 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **9.5**. No harsh or critical moments, no penalty.

> The IMU on this ride was shaking/clipping (loose mount): jerk, steering jerk, turn g-force and bump jolt are left out.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 0 harsh (0.0 per km)

None.

## Events detected

| event | count |
|---|---|
| stop | 3 |
| left turn | 1 |
| right turn | 0 |
| U-turn | 2 |
| speed breaker | 0 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 15:29:47 | 23.0 s | -1.0 s | hardest slow-down 0.00 g (10.0); hardest acceleration after a stop 0.08 g (9.2); forward clearance from depth map 0.62 depth-units |
| 2 | U-turn | 0:28.0 | 15:30:15 | 9.5 s | 26.5 s | speed going into turns 11.13 km/h; forward clearance from depth map 0.67 depth-units |
| 3 | U-turn | 1:27.5 | 15:31:14 | 10.0 s | 86.0 s | speed going into turns 12.46 km/h; forward clearance from depth map 0.88 depth-units |
| 4 | left turn | 2:39.0 | 15:32:26 | 5.0 s | 157.5 s | speed going into turns 13.86 km/h; forward clearance from depth map 0.65 depth-units |
| 5 | stop | 2:49.0 | 15:32:36 | 4.5 s | 167.5 s | hardest slow-down 0.11 g (8.9); hardest acceleration after a stop 0.02 g (9.8) |
| 6 | stop | 2:55.0 | 15:32:42 | 27.0 s | 173.5 s | hardest slow-down 0.02 g (9.8) |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 |  | time to contact with a person in the path (1) | 5.47 / 5.47 s | fine >= 4.00, harsh <= 2.00 s | 0 / 0 |
| braking | 0.25 | **9.5** | hardest slow-down (braking peak) (3) | 0.02 / 0.11 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **9.5** | hardest acceleration after a stop (2) | 0.05 / 0.08 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| turns | 0.20 | n/a | no such events | | | |
| speed_breakers | 0.15 | n/a | no such events | | | |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.033 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- No category scored below 5 and no critical moments.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
