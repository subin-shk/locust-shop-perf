# Locust Performance Test Suite - E-Commerce Shop

A performance testing project for a mock e-commerce API using Locust. It covers load, stress and spike scenarios with login, test data and pass/fail thresholds.

## Quick start

Prerequisites: Python 3.13+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install locust==2.47.0 flask
```

Terminal 1 - start the app under test:

```powershell
python target_app/app.py
```

Terminal 2 - run Locust with the web UI, then open http://localhost:8089:

```powershell
locust -f locustfiles/shop_user.py
```

Headless, one scenario (a profile). The user file and one shape file are named together, and the shape controls the users and ends the run by itself:

```powershell
locust -f locustfiles/shop_user.py,locustfiles/load_shape.py --headless --only-summary
```

Swap `load_shape.py` for `spike_shape.py` or `stress_shape.py`. On Windows there is a shortcut (edit the `locust.exe` path inside `run.cmd` first):

```powershell
.\run load
.\run spike
.\run stress
```

## Project structure

```
locust-portfolio/
├── locustfiles/        # shop_user.py (the user) + load/spike/stress _shape.py
├── target_app/         # Mock shop API (Flask)
├── data/users.csv      # Test accounts (user1-5)
├── results/            # Generated run output (not committed)
└── README.md
```

## Target app endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Health check |
| GET | /products | List products |
| GET | /products/{id} | Product details (ids 1-20) |
| POST | /login | Returns a token |
| POST | /cart | Add item (needs Bearer token) |

## Scenarios

| Profile | File | Shape | Question it answers |
|---|---|---|---|
| Load | load_shape.py | 20 users, steady | Is a normal busy period fine? |
| Spike | spike_shape.py | 5 -> 50 -> 5 users | Does a sudden jump hurt? |
| Stress | stress_shape.py | 100 -> 400 users in steps | Where is the limit? |

Pass/fail: the run exits with code 1 if p95 response time is above 500 ms or any request fails, otherwise 0. Load and spike pass on the current app. Stress is expected to exceed 500 ms, so exit 1 there is a finding, not a bug in the test.

## User journey

`journey_user.py` runs one shopper flow in order: log in once, then repeat browse products -> open a product -> add it to the cart. Besides the normal per-request rows, each pass adds a `JOURNEY  browse to cart` row: the whole trip from opening the product list to the cart reply. It includes the 0.5-1 s pause between steps (`wait_time`), so it is always much larger than the three requests added together (about 1.7 s against about 0.2 s). Do not compare it with the 500 ms single-request limit.

```powershell
locust -f locustfiles/journey_user.py --headless -u 10 -r 5 -t 1m --only-summary
```

The pass/fail check in this file looks at each row on its own: p95 above 500 ms for a request, or above 3000 ms for the journey, gives exit code 1. The 3000 ms is a placeholder until there is a real requirement. The JOURNEY row is also counted in Locust's Aggregated row, so read the per-request rows for single-endpoint timings.

## Results and findings

To be filled in after the baseline and repeat runs.

## Limitations

Locust, the app and the browser share one machine, so very high user counts may reflect the PC's limits rather than the app's.
