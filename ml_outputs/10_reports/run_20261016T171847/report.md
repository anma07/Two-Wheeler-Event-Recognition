# Ride report: run_20261016T171847

## Overall riding quality: **7.5 / 10** (PARTIAL: only 2 of 5 categories could be measured)

Started 17:18:51 IST on 2026-10-16, duration 3.6 min, about 0.6 km, top speed 26 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **8.5**. Penalties: 4 harsh moment(s): -1.00.

> The IMU on this ride was shaking/clipping (loose mount): jerk, steering jerk, turn g-force and bump jolt are left out.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 4 harsh (6.5 per km)

| severity | time in ride | clock time | video time | event | measurement | score |
|---|---|---|---|---|---|---|
| **HARSH** | 0:30.0 | 17:19:21 | 28.5 s | stop | closest vehicle ahead while speeding up: 1.78 m | 1.0 |
| **HARSH** | 0:33.3 | 17:19:24 | 31.8 s | straight | closest vehicle ahead while speeding up: 1.72 m | 1.0 |
| **HARSH** | 1:13.4 | 17:20:04 | 71.9 s | straight | closest person ahead while speeding up: 2.99 m | 1.0 |
| **HARSH** | 1:43.7 | 17:20:35 | 102.2 s | straight | closest vehicle ahead while speeding up: 1.57 m | 1.0 |

## Events detected

| event | count |
|---|---|
| stop | 2 |
| left turn | 0 |
| right turn | 0 |
| U-turn | 2 |
| speed breaker | 0 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 17:18:51 | 25.5 s | -1.0 s | hardest acceleration after a stop 0.11 g (8.9); closest vehicle ahead while speeding up 1.78 m (1.0, **harsh**); forward clearance from depth map 0.71 depth-units |
| 2 | U-turn | 1:26.5 | 17:20:17 | 10.0 s | 85.0 s | speed going into turns 11.95 km/h; closest vehicle ahead while speeding up 17.74 m (10.0); forward clearance from depth map 0.67 depth-units |
| 3 | U-turn | 2:35.0 | 17:21:26 | 11.0 s | 153.5 s | speed going into turns 11.79 km/h; forward clearance from depth map 0.76 depth-units |
| 4 | stop | 3:12.5 | 17:22:03 | 21.0 s | 191.0 s | hardest slow-down 0.01 g (9.9) |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 |  | closest person ahead while speeding up (1) | 2.99 / 2.99 m | fine >= 6.0, harsh <= 3.0 m | 1 / 0 |
|  |  |  | closest vehicle ahead while speeding up (2) | 1.65 / 1.57 m | fine >= 4.0, harsh <= 2.0 m | 2 / 0 |
|  |  |  | time to contact with a vehicle in the path (1) | 7.51 / 7.51 s | fine >= 3.00, harsh <= 1.50 s | 0 / 0 |
| braking | 0.25 | **9.9** | hardest slow-down (braking peak) (1) | 0.01 / 0.01 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **4.9** | hardest acceleration after a stop (1) | 0.11 / 0.11 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (1) | 1.78 / 1.78 m | fine >= 4.0, harsh <= 2.0 m | 1 / 0 |
| turns | 0.20 |  | closest vehicle ahead while speeding up (1) | 17.74 / 17.74 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
| speed_breakers | 0.15 | n/a | no such events | | | |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.033 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- You sped up while close behind another vehicle (median 1.78 m, worst 1.78 m). Keep a bigger gap before accelerating.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
