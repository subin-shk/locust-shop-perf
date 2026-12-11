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

The user journey (checkout) is still to be added.

## Results and findings

To be filled in after the baseline and repeat runs.

## Limitations

Locust, the app and the browser share one machine, so very high user counts may reflect the PC's limits rather than the app's.
