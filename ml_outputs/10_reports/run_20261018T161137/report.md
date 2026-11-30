# Ride report: run_20261018T161137

## Overall riding quality: **8.2 / 10** (PARTIAL: only 2 of 5 categories could be measured)

Started 16:11:41 IST on 2026-10-18, duration 7.0 min, about 1.6 km, top speed 28 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **8.2**. No harsh or critical moments, no penalty.

> The IMU on this ride was shaking/clipping (loose mount): jerk, steering jerk, turn g-force and bump jolt are left out.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 0 harsh (0.0 per km)

None.

## Events detected

| event | count |
|---|---|
| stop | 4 |
| left turn | 3 |
| right turn | 5 |
| U-turn | 1 |
| speed breaker | 0 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 16:11:41 | 42.5 s | -1.0 s | hardest acceleration after a stop 0.17 g (7.7); closest vehicle ahead while speeding up 2.53 m (3.0); forward clearance from depth map 0.74 depth-units |
| 2 | stop | 0:44.5 | 16:12:25 | 1.5 s | 43.0 s | hardest slow-down 0.05 g (9.5); hardest acceleration after a stop 0.17 g (7.7); forward clearance from depth map 0.66 depth-units |
| 3 | left turn | 0:46.0 | 16:12:27 | 2.5 s | 44.5 s | speed going into turns 1.87 km/h; forward clearance from depth map 0.77 depth-units |
| 4 | right turn | 1:46.0 | 16:13:27 | 22.5 s | 104.5 s | speed going into turns 10.89 km/h; forward clearance from depth map 0.54 depth-units |
| 5 | right turn | 3:09.5 | 16:14:50 | 7.0 s | 188.0 s | speed going into turns 18.95 km/h; forward clearance from depth map 0.66 depth-units |
| 6 | right turn | 3:57.5 | 16:15:38 | 5.5 s | 236.0 s | speed going into turns 15.90 km/h; forward clearance from depth map 0.55 depth-units |
| 7 | right turn | 4:04.5 | 16:15:45 | 1.5 s | 243.0 s | speed going into turns 13.52 km/h; forward clearance from depth map 0.72 depth-units |
| 8 | U-turn | 4:33.5 | 16:16:14 | 11.0 s | 272.0 s | speed going into turns 13.04 km/h; forward clearance from depth map 0.67 depth-units |
| 9 | stop | 4:49.0 | 16:16:30 | 10.5 s | 287.5 s | hardest slow-down 0.09 g (9.1); hardest acceleration after a stop 0.13 g (8.7); forward clearance from depth map 0.56 depth-units |
| 10 | left turn | 5:19.0 | 16:17:00 | 9.0 s | 317.5 s | speed going into turns 15.69 km/h; forward clearance from depth map 0.69 depth-units |
| 11 | left turn | 6:29.0 | 16:18:10 | 6.0 s | 387.5 s | speed going into turns 11.98 km/h; forward clearance from depth map 0.57 depth-units |
| 12 | right turn | 6:37.5 | 16:18:18 | 1.0 s | 396.0 s | speed going into turns 4.86 km/h |
| 13 | stop | 6:39.5 | 16:18:20 | 17.5 s | 398.0 s | hardest slow-down 0.07 g (9.3) |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 |  | closest vehicle ahead while speeding up (1) | 2.75 / 2.75 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
| braking | 0.25 | **9.3** | hardest slow-down (braking peak) (3) | 0.07 / 0.09 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **5.5** | hardest acceleration after a stop (3) | 0.17 / 0.17 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (1) | 2.53 / 2.53 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
| turns | 0.20 | n/a | no such events | | | |
| speed_breakers | 0.15 | n/a | no such events | | | |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.038 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- No category scored below 5 and no critical moments.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
