# Ride report: run_20261018T174914

## Overall riding quality: **4.2 / 10**

Started 17:49:18 IST on 2026-10-18, duration 4.7 min, about 0.9 km, top speed 26 km/h, video used for event recognition: yes.

Base score (weighted average of the categories): **5.5**. Penalties: 5 harsh moment(s): -1.25.

![timeline](timeline.png)

## Critical and harsh moments: 0 critical, 5 harsh (5.3 per km)

| severity | time in ride | clock time | video time | event | measurement | score |
|---|---|---|---|---|---|---|
| **HARSH** | 0:48.7 | 17:50:06 | 47.9 s | stop | closest person ahead while speeding up: 2.65 m | 1.0 |
| **HARSH** | 0:50.9 | 17:50:09 | 50.1 s | speed breaker | closest person ahead while speeding up: 2.74 m | 1.0 |
| **HARSH** | 1:47.5 | 17:51:05 | 106.7 s | straight | closest person ahead while speeding up: 2.98 m | 1.0 |
| **HARSH** | 2:27.0 | 17:51:45 | 146.2 s | straight | jerkiness while riding straight: 0.46 g/s | 1.3 |
| **HARSH** | 3:23.3 | 17:52:41 | 202.5 s | straight | closest person ahead while speeding up: 1.61 m | 1.0 |

## Events detected

| event | count |
|---|---|
| stop | 1 |
| left turn | 2 |
| right turn | 1 |
| U-turn | 1 |
| speed breaker | 5 |

### When each event happened

| # | event | start (ride time) | clock time (IST) | duration | video time | measurements (score, severity) |
|---|---|---|---|---|---|---|
| 1 | stop | 0:00.5 | 17:49:18 | 44.0 s | -0.3 s | hardest slow-down 0.00 g (10.0); hardest acceleration after a stop 0.09 g (9.1); closest person ahead while speeding up 2.65 m (1.0, **harsh**); forward clearance from depth map 0.71 depth-units |
| 2 | left turn | 0:46.5 | 17:50:04 | 1.5 s | 45.7 s | sideways g-force in turns 0.04 g (9.7); jerky steering in turns 20.46 deg/s^2 (7.2); speed going into turns 6.19 km/h; closest person ahead while speeding up 4.22 m (4.0); forward clearance from depth map 0.78 depth-units |
| 3 | speed breaker | 0:52.0 | 17:50:10 | 1.5 s | 51.2 s | speed over speed breakers 15.58 km/h (2.5); vertical jolt over speed breakers 1.94 g (2.7); closest person ahead while speeding up 2.74 m (1.0, **harsh**) |
| 4 | speed breaker | 2:03.0 | 17:51:21 | 1.5 s | 122.2 s | speed over speed breakers 11.77 km/h (5.1); vertical jolt over speed breakers 1.53 g (4.1); forward clearance from depth map 0.73 depth-units |
| 5 | U-turn | 2:04.5 | 17:51:22 | 22.5 s | 123.7 s | sideways g-force in turns 0.12 g (9.1); jerky steering in turns 19.49 deg/s^2 (7.4); speed going into turns 11.47 km/h; forward clearance from depth map 0.61 depth-units |
| 6 | speed breaker | 2:31.5 | 17:51:49 | 2.0 s | 150.7 s | speed over speed breakers 8.75 km/h (7.6); vertical jolt over speed breakers 2.06 g (2.3); closest person ahead while speeding up 7.54 m (8.9); time to contact with a person in the path 9.64 s (10.0); forward clearance from depth map 0.77 depth-units |
| 7 | left turn | 2:33.5 | 17:51:51 | 1.0 s | 152.7 s | sideways g-force in turns 0.09 g (9.3); jerky steering in turns 18.96 deg/s^2 (7.7); speed going into turns 9.37 km/h; closest person ahead while speeding up 4.29 m (4.2); time to contact with a person in the path 4.97 s (8.9); forward clearance from depth map 0.83 depth-units |
| 8 | speed breaker | 3:01.5 | 17:52:19 | 0.5 s | 180.7 s | speed over speed breakers 11.29 km/h (5.6); vertical jolt over speed breakers 1.39 g (5.1); time to contact with a person in the path 10.30 s (10.0); forward clearance from depth map 0.57 depth-units |
| 9 | right turn | 3:45.5 | 17:53:03 | 10.0 s | 224.7 s | sideways g-force in turns 0.14 g (8.9); jerky steering in turns 19.69 deg/s^2 (7.4); speed going into turns 13.27 km/h; closest person ahead while speeding up 7.12 m (8.8); closest vehicle ahead while speeding up 2.69 m (3.6); time to contact with a vehicle in the path 3.90 s (8.9); forward clearance from depth map 0.65 depth-units |
| 10 | speed breaker | 4:15.0 | 17:53:33 | 2.0 s | 254.2 s | speed over speed breakers 12.07 km/h (4.8); vertical jolt over speed breakers 1.79 g (3.1); forward clearance from depth map 0.77 depth-units |

### Hard braking without a stop, and near misses

| time in ride | clock time | video time | what | measurement (score, severity) |
|---|---|---|---|---|
| 4:15.7 | 17:53:33 | 254.9 s | hard braking | hardest slow-down (braking peak): 0.18 g (7.0) |

## Scores per category

Each measurement is scored 1-10. Braking, starting, turn g-force, gaps to people/vehicles and forward clearance use fixed limits; smoothness, steering jerk and speed breakers are compared with our recorded rides (same scooter where it matters). Within a measurement, bad events weigh more than good ones (badness-weighted mean).

| category | weight | score | measurement | this ride (median / worst) | reference | harsh / critical |
|---|---|---|---|---|---|---|
| smoothness | 0.30 | **3.2** | closest person ahead while speeding up (5) | 3.04 / 1.61 m | fine >= 6.0, harsh <= 3.0 m | 2 / 0 |
|  |  |  | time to contact with a person in the path (2) | 2.18 / 2.17 s | fine >= 4.00, harsh <= 2.00 s | 0 / 0 |
|  |  |  | jerkiness while riding straight (7) | 0.29 / 0.46 g/s | typical 0.30 g/s | 1 / 0 |
|  |  |  | closest vehicle ahead while speeding up (3) | 4.39 / 2.98 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
| braking | 0.25 | **7.7** | hardest slow-down (braking peak) (2) | 0.09 / 0.18 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| starting | 0.10 | **5.0** | closest person ahead while speeding up (1) | 2.65 / 2.65 m | fine >= 6.0, harsh <= 3.0 m | 1 / 0 |
|  |  |  | hardest acceleration after a stop (1) | 0.09 / 0.09 g | fine <= 0.15, harsh >= 0.30 g | 0 / 0 |
| turns | 0.20 | **7.1** | closest person ahead while speeding up (3) | 4.29 / 4.22 m | fine >= 6.0, harsh <= 3.0 m | 0 / 0 |
|  |  |  | time to contact with a person in the path (1) | 4.97 / 4.97 s | fine >= 4.00, harsh <= 2.00 s | 0 / 0 |
|  |  |  | sideways g-force in turns (4) | 0.11 / 0.14 g | fine <= 0.20, harsh >= 0.35 g | 0 / 0 |
|  |  |  | jerky steering in turns (4) | 19.59 / 20.46 deg/s^2 | typical 24.50 deg/s^2 | 0 / 0 |
|  |  |  | closest vehicle ahead while speeding up (1) | 2.69 / 2.69 m | fine >= 4.0, harsh <= 2.0 m | 0 / 0 |
|  |  |  | time to contact with a vehicle in the path (1) | 3.90 / 3.90 s | fine >= 3.00, harsh <= 1.50 s | 0 / 0 |
| speed_breakers | 0.15 | **4.7** | vertical jolt over speed breakers (5) | 1.79 / 2.06 g | typical 1.37 g | 0 / 0 |
|  |  |  | speed over speed breakers (5) | 11.77 / 15.58 km/h | typical 11.57 km/h | 0 / 0 |
|  |  |  | closest person ahead while speeding up (2) | 5.14 / 2.74 m | fine >= 6.0, harsh <= 3.0 m | 1 / 0 |
|  |  |  | time to contact with a person in the path (2) | 9.97 / 9.64 s | fine >= 4.00, harsh <= 2.00 s | 0 / 0 |

## Road Surface Conditions (Context from Depth Perception)

- **Measured road surface texture**: 0.027 depth-std (Smooth / flat road)
- *Contextual information: Road roughness describes the road environment and does not penalise the rider's score.*

## Tips

- You sped up while people were close ahead (median 3.04 m, worst 1.61 m). Ease off and give pedestrians room.
- You sped up while people were close ahead (median 5.14 m, worst 2.74 m). Ease off and give pedestrians room.

---
How this score is calculated: see the scoring method document. Limits and weights: config.yaml -> quality.
