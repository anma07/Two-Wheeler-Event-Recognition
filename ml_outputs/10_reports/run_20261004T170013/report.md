# Ride report: run_20261004T170013

## Overall riding quality: **6.1 / 10**

Started 17:00:14 IST on 2026-10-04, duration 3.8 min, about 0.4 km, top speed 17 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **6.9**. Penalties: 3 harsh moment(s): -0.75.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 3 harsh (7.7 per km)

| severity | time in ride | clock time | video time | event | measurement | score |
|---|---|---|---|---|---|---|
| **HARSH** | 1:48.2 | 17:02:02 | 107.3 s | speed breaker | closest vehicle ahead while speeding up: 1.77 m | 1.0 |
| **HARSH** | 2:43.5 | 17:02:57 | 162.6 s | speed breaker | closest person ahead while speeding up: 2.65 m | 1.0 |
| **HARSH** | 2:44.5 | 17:02:58 | 163.6 s | speed breaker | vertical jolt over speed breakers: 2.63 g | 1.2 |

## Events detected

| event | count |
|---|---|
| stop | 4 |
| left turn | 1 |
| right turn | 0 |
| U-turn | 2 |
| speed breaker | 8 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 17:00:14 | 10.0 s | -0.4 s | - |
| 2 | stop | 0:13.0 | 17:00:27 | 4.5 s | 12.1 s | hardest acceleration after a stop 0.04 g (9.6) |
| 3 | speed breaker | 1:43.0 | 17:01:57 | 2.0 s | 102.1 s | speed over speed breakers 8.63 km/h (7.7); vertical jolt over speed breakers 1.46 g (4.3); closest vehicle ahead while speeding up 6.37 m (9.4); forward clearance from depth map 0.80 depth-units |
| 4 | speed breaker | 1:47.0 | 17:02:01 | 1.0 s | 106.1 s | speed over speed breakers 10.26 km/h (6.3); vertical jolt over speed breakers 0.95 g (8.9); closest vehicle ahead while speeding up 1.77 m (1.0, **harsh**) |
| 5 | speed breaker | 1:49.5 | 17:02:03 | 3.0 s | 108.6 s | speed over speed breakers 11.86 km/h (5.0); vertical jolt over speed breakers 1.28 g (6.4); forward clearance from depth map 0.61 depth-units |
| 6 | speed breaker | 2:01.5 | 17:02:15 | 1.5 s | 120.6 s | speed over speed breakers 12.84 km/h (4.3); vertical jolt over speed breakers 0.99 g (8.5); forward clearance from depth map 0.73 depth-units |
| 7 | U-turn | 2:03.0 | 17:02:17 | 8.0 s | 122.1 s | sideways g-force in turns 0.10 g (9.3); jerky steering in turns 19.23 deg/s^2 (7.6); speed going into turns 12.34 km/h; time to contact with a vehicle in the path 26.49 s (10.0); forward clearance from depth map 0.74 depth-units |
| 8 | stop | 2:11.0 | 17:02:25 | 4.5 s | 130.1 s | hardest slow-down 0.06 g (9.4); hardest acceleration after a stop 0.07 g (9.3); closest vehicle ahead while speeding up 3.05 m (4.9); forward clearance from depth map 0.82 depth-units |
| 9 | left turn | 2:15.5 | 17:02:29 | 1.0 s | 134.6 s | sideways g-force in turns 0.02 g (9.9); jerky steering in turns 38.33 deg/s^2 (2.3); speed going into turns 1.91 km/h |
| 10 | speed breaker | 2:32.5 | 17:02:46 | 2.5 s | 151.6 s | speed over speed breakers 10.73 km/h (6.2); vertical jolt over speed breakers 1.44 g (4.6); forward clearance from depth map 0.69 depth-units |
| 11 | speed breaker | 2:43.5 | 17:02:57 | 2.0 s | 162.6 s | speed over speed breakers 12.03 km/h (4.9); vertical jolt over speed breakers 2.63 g (1.2, **harsh**); closest person ahead while speeding up 2.65 m (1.0, **harsh**); forward clearance from depth map 0.56 depth-units |
| 12 | speed breaker | 2:52.5 | 17:03:06 | 1.0 s | 171.6 s | speed over speed breakers 14.78 km/h (3.1); vertical jolt over speed breakers 1.32 g (6.1); forward clearance from depth map 0.71 depth-units |
| 13 | speed breaker | 3:04.5 | 17:03:18 | 2.5 s | 183.6 s | vertical jolt over speed breakers 2.02 g (2.6) |
| 14 | U-turn | 3:07.0 | 17:03:21 | 10.5 s | 186.1 s | jerky steering in turns 25.14 deg/s^2 (5.6); speed going into turns 7.50 km/h |
| 15 | stop | 3:23.5 | 17:03:37 | 21.0 s | 202.6 s | - |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 | **6.2** | closest person ahead while speeding up (1) | 3.88 / 3.88 m | fine >= 6.0, harsh <= 3.0 m | 0 / 0 |
|  |  |  | time to contact with a person in the path (1) | 6.90 / 6.90 s | fine >= 4.00, harsh <= 2.00 s | 0 / 0 |
|  |  |  | jerkiness while riding straight (6) | 0.42 / 0.53 g/s | typical 0.48 g/s | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (4) | 4.07 / 2.39 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
|  |  |  | time to contact with a vehicle in the path (1) | 5.08 / 5.08 s | fine >= 3.00, harsh <= 1.50 s | 0 / 0 |
| braking | 0.25 | **9.4** | hardest slow-down (braking peak) (1) | 0.06 / 0.06 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **7.2** | hardest acceleration after a stop (2) | 0.06 / 0.07 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (1) | 3.05 / 3.05 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
| turns | 0.20 | **7.7** | sideways g-force in turns (2) | 0.06 / 0.10 g | fine <= 0.20, harsh >= 0.35 g | 0 / 0 |
|  |  |  | jerky steering in turns (3) | 25.14 / 38.33 deg/s^2 | typical 26.21 deg/s^2 | 0 / 0 |
|  |  |  | time to contact with a vehicle in the path (1) | 26.49 / 26.49 s | fine >= 3.00, harsh <= 1.50 s | 0 / 0 |
| speed_breakers | 0.15 | **2.6** | vertical jolt over speed breakers (8) | 1.38 / 2.63 g | typical 1.38 g | 1 / 0 |
|  |  |  | speed over speed breakers (7) | 11.86 / 14.78 km/h | typical 11.57 km/h | 0 / 0 |
|  |  |  | closest person ahead while speeding up (1) | 2.65 / 2.65 m | fine >= 6.0, harsh <= 3.0 m | 1 / 0 |
|  |  |  | closest vehicle ahead while speeding up (2) | 4.07 / 1.77 m | fine >= 4.0, harsh <= 2.0 m | 1 / 0 |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.029 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- You sped up while people were close ahead (median 2.65 m, worst 2.65 m). Ease off and give pedestrians room.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
