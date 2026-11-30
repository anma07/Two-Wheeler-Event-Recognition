# Ride report: run_20261018T160306

## Overall riding quality: **9.6 / 10** (PARTIAL: only 2 of 5 categories could be measured)

Started 16:03:10 IST on 2026-10-18, duration 7.7 min, about 1.8 km, top speed 32 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **9.6**. No harsh or critical moments, no penalty.

> The IMU on this ride was shaking/clipping (loose mount): jerk, steering jerk, turn g-force and bump jolt are left out.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 0 harsh (0.0 per km)

None.

## Events detected

| event | count |
|---|---|
| stop | 3 |
| left turn | 6 |
| right turn | 10 |
| U-turn | 0 |
| speed breaker | 0 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 16:03:10 | 4.0 s | -1.1 s | hardest slow-down 0.01 g (9.9); hardest acceleration after a stop 0.02 g (9.8) |
| 2 | stop | 0:06.0 | 16:03:16 | 18.0 s | 4.5 s | hardest slow-down 0.02 g (9.8); hardest acceleration after a stop 0.13 g (8.7); forward clearance from depth map 0.87 depth-units |
| 3 | right turn | 0:25.5 | 16:03:35 | 1.0 s | 23.9 s | speed going into turns 8.14 km/h; forward clearance from depth map 0.89 depth-units |
| 4 | left turn | 1:25.5 | 16:04:35 | 2.5 s | 84.0 s | speed going into turns 13.78 km/h; forward clearance from depth map 0.49 depth-units |
| 5 | right turn | 1:33.0 | 16:04:43 | 1.5 s | 91.5 s | speed going into turns 9.75 km/h; forward clearance from depth map 0.73 depth-units |
| 6 | left turn | 1:35.5 | 16:04:45 | 6.0 s | 94.0 s | speed going into turns 8.23 km/h |
| 7 | right turn | 1:41.5 | 16:04:51 | 5.0 s | 100.0 s | speed going into turns 3.65 km/h; forward clearance from depth map 0.70 depth-units |
| 8 | right turn | 2:09.5 | 16:05:19 | 1.5 s | 128.0 s | speed going into turns 9.69 km/h |
| 9 | right turn | 2:48.5 | 16:05:58 | 5.5 s | 166.9 s | speed going into turns 17.59 km/h; forward clearance from depth map 0.61 depth-units |
| 10 | right turn | 3:39.0 | 16:06:49 | 7.5 s | 217.4 s | speed going into turns 12.08 km/h; forward clearance from depth map 0.61 depth-units |
| 11 | right turn | 4:09.5 | 16:07:19 | 1.0 s | 247.9 s | speed going into turns 13.78 km/h; forward clearance from depth map 0.69 depth-units |
| 12 | right turn | 4:11.5 | 16:07:21 | 13.0 s | 249.9 s | speed going into turns 11.33 km/h; forward clearance from depth map 0.64 depth-units |
| 13 | right turn | 4:51.5 | 16:08:01 | 1.5 s | 289.9 s | speed going into turns 8.53 km/h |
| 14 | left turn | 4:53.0 | 16:08:03 | 5.0 s | 291.4 s | speed going into turns 6.48 km/h |
| 15 | right turn | 4:58.0 | 16:08:08 | 7.5 s | 296.4 s | speed going into turns 2.62 km/h; forward clearance from depth map 0.59 depth-units |
| 16 | left turn | 5:29.0 | 16:08:39 | 9.5 s | 327.4 s | speed going into turns 7.48 km/h; forward clearance from depth map 0.72 depth-units |
| 17 | left turn | 6:03.5 | 16:09:13 | 6.0 s | 361.9 s | speed going into turns 19.20 km/h; forward clearance from depth map 0.68 depth-units |
| 18 | left turn | 7:09.0 | 16:10:19 | 6.5 s | 427.4 s | speed going into turns 9.88 km/h; forward clearance from depth map 0.57 depth-units |
| 19 | stop | 7:20.5 | 16:10:30 | 21.5 s | 438.9 s | hardest slow-down 0.05 g (9.5); hardest acceleration after a stop 0.00 g (10.0) |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 |  | closest person ahead while speeding up (2) | 5.39 / 3.39 m | fine >= 6.0, harsh <= 3.0 m | 0 / 0 |
| braking | 0.25 | **9.7** | hardest slow-down (braking peak) (3) | 0.02 / 0.05 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **9.4** | hardest acceleration after a stop (3) | 0.02 / 0.13 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| turns | 0.20 | n/a | no such events | | | |
| speed_breakers | 0.15 | n/a | no such events | | | |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.037 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- No category scored below 5 and no critical moments.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
