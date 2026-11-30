# Ride report: run_20261018T172449

## Overall riding quality: **6.6 / 10**

Started 17:27:00 IST on 2026-10-18, duration 8.1 min, about 1.3 km, top speed 21 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **7.3**. Penalties: 3 harsh moment(s): -0.75.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 3 harsh (2.3 per km)

| severity | time in ride | clock time | video time | event | measurement | score |
|---|---|---|---|---|---|---|
| **HARSH** | 1:20.6 | 17:28:21 | 78.6 s | straight | closest person ahead while speeding up: 2.58 m | 1.0 |
| **HARSH** | 4:06.0 | 17:31:06 | 244.0 s | straight | closest person ahead while speeding up: 2.35 m | 1.0 |
| **HARSH** | 7:35.1 | 17:34:35 | 453.1 s | left turn | time to contact with a person in the path: 1.88 s | 1.0 |

## Events detected

| event | count |
|---|---|
| stop | 2 |
| left turn | 1 |
| right turn | 2 |
| U-turn | 2 |
| speed breaker | 7 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 17:27:01 | 57.5 s | -1.5 s | hardest slow-down 0.03 g (9.7); hardest acceleration after a stop 0.08 g (9.2) |
| 2 | speed breaker | 2:33.5 | 17:29:34 | 1.5 s | 151.5 s | speed over speed breakers 10.21 km/h (6.4); vertical jolt over speed breakers 1.25 g (6.0); forward clearance from depth map 0.80 depth-units |
| 3 | U-turn | 2:35.5 | 17:29:36 | 33.0 s | 153.5 s | sideways g-force in turns 0.13 g (9.0); jerky steering in turns 30.87 deg/s^2 (3.8); speed going into turns 10.05 km/h; closest person ahead while speeding up 10.46 m (9.6); closest vehicle ahead while speeding up 8.86 m (10.0); time to contact with a vehicle in the path 12.30 s (10.0); forward clearance from depth map 0.55 depth-units |
| 4 | right turn | 4:33.5 | 17:31:34 | 8.5 s | 271.5 s | sideways g-force in turns 0.14 g (9.0); jerky steering in turns 32.86 deg/s^2 (3.1); speed going into turns 14.03 km/h; forward clearance from depth map 0.71 depth-units |
| 5 | speed breaker | 5:07.0 | 17:32:07 | 2.0 s | 305.0 s | speed over speed breakers 13.15 km/h (4.1); vertical jolt over speed breakers 1.44 g (4.8); forward clearance from depth map 0.86 depth-units |
| 6 | right turn | 5:51.5 | 17:32:52 | 2.0 s | 349.5 s | sideways g-force in turns 0.02 g (9.9); jerky steering in turns 22.23 deg/s^2 (6.2); speed going into turns 5.10 km/h |
| 7 | speed breaker | 5:53.5 | 17:32:54 | 2.5 s | 351.5 s | speed over speed breakers 4.75 km/h (9.3); vertical jolt over speed breakers 0.58 g (9.4) |
| 8 | U-turn | 5:56.0 | 17:32:56 | 10.5 s | 354.0 s | sideways g-force in turns 0.09 g (9.3); jerky steering in turns 35.07 deg/s^2 (2.7); speed going into turns 5.19 km/h |
| 9 | speed breaker | 6:06.5 | 17:33:07 | 2.5 s | 364.5 s | speed over speed breakers 5.11 km/h (9.3); vertical jolt over speed breakers 0.94 g (8.1) |
| 10 | speed breaker | 6:23.5 | 17:33:24 | 1.5 s | 381.5 s | speed over speed breakers 13.81 km/h (3.7); vertical jolt over speed breakers 2.16 g (2.0); forward clearance from depth map 0.76 depth-units |
| 11 | speed breaker | 6:48.0 | 17:33:48 | 2.5 s | 406.0 s | speed over speed breakers 7.82 km/h (7.9); vertical jolt over speed breakers 1.04 g (7.4); forward clearance from depth map 0.78 depth-units |
| 12 | speed breaker | 7:22.0 | 17:34:22 | 2.5 s | 440.0 s | speed over speed breakers 9.03 km/h (7.3); vertical jolt over speed breakers 1.09 g (7.2); forward clearance from depth map 0.72 depth-units |
| 13 | left turn | 7:24.5 | 17:34:25 | 33.5 s | 442.5 s | sideways g-force in turns 0.12 g (9.1); jerky steering in turns 24.50 deg/s^2 (5.2); speed going into turns 8.23 km/h; closest person ahead while speeding up 9.73 m (9.4); time to contact with a person in the path 1.88 s (1.0, **harsh**); forward clearance from depth map 0.61 depth-units |
| 14 | stop | 7:58.0 | 17:34:58 | 9.0 s | 476.0 s | hardest slow-down 0.01 g (9.9) |

### Hard braking without a stop, and near misses

None.

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 | **6.0** | closest person ahead while speeding up (6) | 8.04 / 2.35 m | fine >= 6.0, harsh <= 3.0 m | 2 / 0 |
|  |  |  | time to contact with a person in the path (2) | 5.14 / 3.50 s | fine >= 4.00, harsh <= 2.00 s | 0 / 0 |
|  |  |  | jerkiness while riding straight (7) | 0.34 / 0.45 g/s | typical 0.30 g/s | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (3) | 4.07 / 3.61 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
|  |  |  | time to contact with a vehicle in the path (1) | 5.84 / 5.84 s | fine >= 3.00, harsh <= 1.50 s | 0 / 0 |
| braking | 0.25 | **9.8** | hardest slow-down (braking peak) (2) | 0.02 / 0.03 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **9.2** | hardest acceleration after a stop (1) | 0.08 / 0.08 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| turns | 0.20 | **7.2** | closest person ahead while speeding up (2) | 10.09 / 9.73 m | fine >= 6.0, harsh <= 3.0 m | 0 / 0 |
|  |  |  | time to contact with a person in the path (1) | 1.88 / 1.88 s | fine >= 4.00, harsh <= 2.00 s | 1 / 0 |
|  |  |  | sideways g-force in turns (5) | 0.12 / 0.14 g | fine <= 0.20, harsh >= 0.35 g | 0 / 0 |
|  |  |  | jerky steering in turns (5) | 30.87 / 35.07 deg/s^2 | typical 24.50 deg/s^2 | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (1) | 8.86 / 8.86 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
|  |  |  | time to contact with a vehicle in the path (1) | 12.30 / 12.30 s | fine >= 3.00, harsh <= 1.50 s | 0 / 0 |
| speed_breakers | 0.15 | **4.8** | vertical jolt over speed breakers (7) | 1.09 / 2.16 g | typical 1.37 g | 0 / 0 |
|  |  |  | speed over speed breakers (7) | 9.03 / 13.81 km/h | typical 11.57 km/h | 0 / 0 |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.027 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- You took speed breakers with a harder jolt than most riders (median 1.09 g, worst 2.16 g). Slow down more and stay relaxed on the bike.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
