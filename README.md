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
locust -f locustfiles/shop_load_test.py
```

Headless (for CI):

```powershell
locust -f locustfiles/shop_load_test.py --headless -u 50 -r 10 -t 60s --csv=results/load_test
```

## Project structure

```
locust-portfolio/
├── locustfiles/        # Locust test scripts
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

To be documented as they are built: load, stress, spike, user journey.

## Results and findings

To be filled in after the baseline and repeat runs.

## Limitations

Locust, the app and the browser share one machine, so very high user counts may reflect the PC's limits rather than the app's.
