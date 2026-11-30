# Ride report: run_20261018T155402

## Overall riding quality: **9.3 / 10** (PARTIAL: only 2 of 5 categories could be measured)

Started 15:54:06 IST on 2026-10-18, duration 8.3 min, about 1.9 km, top speed 24 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **9.3**. No harsh or critical moments, no penalty.

> The IMU on this ride was shaking/clipping (loose mount): jerk, steering jerk, turn g-force and bump jolt are left out.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 0 harsh (0.0 per km)

None.

## Events detected

| event | count |
|---|---|
| stop | 6 |
| left turn | 4 |
| right turn | 6 |
| U-turn | 2 |
| speed breaker | 0 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 15:54:06 | 1.5 s | -0.9 s | hardest slow-down 0.00 g (10.0); hardest acceleration after a stop 0.02 g (9.8) |
| 2 | stop | 0:04.0 | 15:54:10 | 10.0 s | 2.6 s | hardest slow-down 0.02 g (9.8); hardest acceleration after a stop 0.04 g (9.6) |
| 3 | stop | 0:18.5 | 15:54:24 | 3.5 s | 17.1 s | hardest slow-down 0.03 g (9.7); hardest acceleration after a stop 0.17 g (7.7); forward clearance from depth map 0.66 depth-units |
| 4 | stop | 0:24.5 | 15:54:30 | 2.0 s | 23.1 s | hardest slow-down 0.03 g (9.7); hardest acceleration after a stop 0.17 g (7.7); forward clearance from depth map 0.62 depth-units |
| 5 | left turn | 0:26.5 | 15:54:32 | 2.5 s | 25.1 s | speed going into turns 1.64 km/h |
| 6 | right turn | 1:26.0 | 15:55:32 | 19.5 s | 84.6 s | speed going into turns 17.88 km/h; forward clearance from depth map 0.58 depth-units |
| 7 | right turn | 2:48.5 | 15:56:54 | 7.5 s | 167.1 s | speed going into turns 19.64 km/h; forward clearance from depth map 0.59 depth-units |
| 8 | right turn | 3:45.0 | 15:57:51 | 2.5 s | 223.6 s | speed going into turns 12.11 km/h; forward clearance from depth map 0.74 depth-units |
| 9 | right turn | 3:48.5 | 15:57:54 | 5.0 s | 227.1 s | speed going into turns 10.48 km/h; forward clearance from depth map 0.60 depth-units |
| 10 | right turn | 4:24.5 | 15:58:30 | 8.5 s | 263.1 s | speed going into turns 11.14 km/h; forward clearance from depth map 0.63 depth-units |
| 11 | right turn | 5:02.0 | 15:59:08 | 1.5 s | 300.6 s | speed going into turns 9.91 km/h; forward clearance from depth map 0.80 depth-units |
| 12 | U-turn | 5:04.0 | 15:59:10 | 5.0 s | 302.6 s | speed going into turns 8.54 km/h |
| 13 | stop | 5:09.0 | 15:59:15 | 9.0 s | 307.6 s | hardest slow-down 0.06 g (9.4); hardest acceleration after a stop 0.06 g (9.4) |
| 14 | U-turn | 5:18.0 | 15:59:24 | 5.5 s | 316.6 s | speed going into turns 1.81 km/h |
| 15 | left turn | 5:47.5 | 15:59:53 | 7.5 s | 346.1 s | speed going into turns 9.20 km/h; forward clearance from depth map 0.71 depth-units |
| 16 | left turn | 6:29.5 | 16:00:35 | 4.0 s | 388.1 s | speed going into turns 11.87 km/h; closest person ahead while speeding up 6.73 m (8.7); forward clearance from depth map 0.68 depth-units |
| 17 | left turn | 7:43.0 | 16:01:49 | 6.0 s | 461.6 s | speed going into turns 10.90 km/h; forward clearance from depth map 0.61 depth-units |
| 18 | stop | 7:55.0 | 16:02:01 | 19.5 s | 473.6 s | hardest slow-down 0.06 g (9.4) |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 |  | closest person ahead while speeding up (2) | 5.09 / 4.61 m | fine >= 6.0, harsh <= 3.0 m | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (1) | 4.21 / 4.21 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
| braking | 0.25 | **9.7** | hardest slow-down (braking peak) (6) | 0.03 / 0.06 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **8.4** | hardest acceleration after a stop (5) | 0.06 / 0.17 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| turns | 0.20 |  | closest person ahead while speeding up (1) | 6.73 / 6.73 m | fine >= 6.0, harsh <= 3.0 m | 0 / 0 |
| speed_breakers | 0.15 | n/a | no such events | | | |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.039 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- No category scored below 5 and no critical moments.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
