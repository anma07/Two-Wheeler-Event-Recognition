# Ride report: run_20261016T174017

## Overall riding quality: **5.9 / 10**

Started 17:40:21 IST on 2026-10-16, duration 3.8 min, about 0.6 km, top speed 21 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **6.7**. Penalties: 3 harsh moment(s): -0.75.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 3 harsh (4.9 per km)

| severity | time in ride | clock time | video time | event | measurement | score |
|---|---|---|---|---|---|---|
| **HARSH** | 0:31.0 | 17:40:52 | 29.5 s | stop | closest person ahead while speeding up: 1.62 m | 1.0 |
| **HARSH** | 1:26.1 | 17:41:47 | 84.6 s | straight | closest person ahead while speeding up: 2.85 m | 1.0 |
| **HARSH** | 2:45.4 | 17:43:06 | 163.9 s | straight | closest person ahead while speeding up: 2.88 m | 1.0 |

## Events detected

| event | count |
|---|---|
| stop | 3 |
| left turn | 0 |
| right turn | 2 |
| U-turn | 0 |
| speed breaker | 7 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 17:40:21 | 17.0 s | -1.0 s | hardest slow-down 0.00 g (10.0); hardest acceleration after a stop 0.05 g (9.5) |
| 2 | stop | 0:19.5 | 17:40:40 | 6.0 s | 18.0 s | hardest slow-down 0.06 g (9.4); hardest acceleration after a stop 0.12 g (8.8); closest person ahead while speeding up 1.62 m (1.0, **harsh**); forward clearance from depth map 0.66 depth-units |
| 3 | speed breaker | 0:34.0 | 17:40:55 | 1.5 s | 32.5 s | speed over speed breakers 14.26 km/h (3.4); vertical jolt over speed breakers 2.22 g (1.9) |
| 4 | speed breaker | 1:04.0 | 17:41:25 | 3.0 s | 62.5 s | speed over speed breakers 8.86 km/h (7.5); vertical jolt over speed breakers 2.24 g (1.8); closest person ahead while speeding up 3.24 m (1.6); time to contact with a person in the path 17.17 s (10.0); forward clearance from depth map 0.78 depth-units |
| 5 | speed breaker | 1:31.0 | 17:41:52 | 1.5 s | 89.5 s | speed over speed breakers 11.28 km/h (5.6); vertical jolt over speed breakers 2.09 g (2.2); forward clearance from depth map 0.58 depth-units |
| 6 | right turn | 1:35.0 | 17:41:56 | 7.5 s | 93.5 s | sideways g-force in turns 0.12 g (9.1); jerky steering in turns 14.63 deg/s^2 (8.7); speed going into turns 14.71 km/h; closest vehicle ahead while speeding up 2.27 m (2.0); forward clearance from depth map 0.52 depth-units |
| 7 | speed breaker | 1:42.5 | 17:42:03 | 1.5 s | 101.0 s | speed over speed breakers 9.66 km/h (6.8); vertical jolt over speed breakers 1.47 g (4.5); forward clearance from depth map 0.66 depth-units |
| 8 | right turn | 1:44.0 | 17:42:05 | 8.0 s | 102.5 s | sideways g-force in turns 0.12 g (9.1); jerky steering in turns 20.38 deg/s^2 (7.3); speed going into turns 9.96 km/h; forward clearance from depth map 0.68 depth-units |
| 9 | speed breaker | 1:53.0 | 17:42:14 | 1.5 s | 111.5 s | speed over speed breakers 14.46 km/h (3.3); vertical jolt over speed breakers 1.37 g (5.2); forward clearance from depth map 0.63 depth-units |
| 10 | speed breaker | 2:19.0 | 17:42:40 | 2.0 s | 137.5 s | speed over speed breakers 13.03 km/h (4.2); vertical jolt over speed breakers 1.57 g (3.8); closest person ahead while speeding up 10.04 m (9.5); forward clearance from depth map 0.65 depth-units |
| 11 | speed breaker | 2:48.5 | 17:43:09 | 1.5 s | 167.0 s | speed over speed breakers 16.80 km/h (1.8); vertical jolt over speed breakers 1.87 g (2.8); forward clearance from depth map 0.64 depth-units |
| 12 | stop | 3:02.0 | 17:43:23 | 44.0 s | 180.5 s | hardest slow-down 0.08 g (9.2) |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 | **6.1** | closest person ahead while speeding up (4) | 2.96 / 2.85 m | fine >= 6.0, harsh <= 3.0 m | 2 / 0 |
|  |  |  | time to contact with a person in the path (3) | 9.74 / 5.09 s | fine >= 4.00, harsh <= 2.00 s | 0 / 0 |
|  |  |  | jerkiness while riding straight (7) | 0.32 / 0.38 g/s | typical 0.30 g/s | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (3) | 11.19 / 6.78 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
| braking | 0.25 | **9.5** | hardest slow-down (braking peak) (3) | 0.06 / 0.08 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **5.1** | closest person ahead while speeding up (1) | 1.62 / 1.62 m | fine >= 6.0, harsh <= 3.0 m | 1 / 0 |
|  |  |  | hardest acceleration after a stop (2) | 0.09 / 0.12 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| turns | 0.20 | **6.3** | sideways g-force in turns (2) | 0.12 / 0.12 g | fine <= 0.20, harsh >= 0.35 g | 0 / 0 |
|  |  |  | jerky steering in turns (2) | 17.50 / 20.38 deg/s^2 | typical 24.50 deg/s^2 | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (1) | 2.27 / 2.27 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
| speed_breakers | 0.15 | **4.6** | vertical jolt over speed breakers (7) | 1.87 / 2.24 g | typical 1.37 g | 0 / 0 |
|  |  |  | speed over speed breakers (7) | 13.03 / 16.80 km/h | typical 11.57 km/h | 0 / 0 |
|  |  |  | closest person ahead while speeding up (2) | 6.64 / 3.24 m | fine >= 6.0, harsh <= 3.0 m | 0 / 0 |
|  |  |  | time to contact with a person in the path (1) | 17.17 / 17.17 s | fine >= 4.00, harsh <= 2.00 s | 0 / 0 |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.028 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- You sped up while people were close ahead (median 6.64 m, worst 3.24 m). Ease off and give pedestrians room.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
