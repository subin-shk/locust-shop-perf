# Locust Performance Test Suite - E-Commerce Shop

[![Load test](https://github.com/subin-shk/locust-shop-perf/actions/workflows/load-test.yml/badge.svg)](https://github.com/subin-shk/locust-shop-perf/actions/workflows/load-test.yml)

A performance testing project for a mock e-commerce API using Locust. It covers load, stress and spike scenarios with login, test data and pass/fail thresholds.

## Quick start

Prerequisites: Python 3.13+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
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

Swap `load_shape.py` for `spike_shape.py` or `stress_shape.py`. On Windows there is a shortcut. It uses the project's `.venv` if there is one, otherwise `locust` from PATH:

```powershell
.\run load
.\run spike
.\run stress
```

## Continuous integration

Every push runs the **load profile** in GitHub Actions ([`.github/workflows/load-test.yml`](.github/workflows/load-test.yml)) on a fresh Ubuntu machine: install, start the app, wait for `/health`, then run Locust headless. The job fails when Locust exits with code 1 (p95 above 500 ms, a failed request, or fewer than 100 requests). The CSV and HTML reports are uploaded as the `load-test-results` artifact, even when the job fails.

Only the load profile runs in CI. Stress is expected to exceed the threshold, so it would fail on every push.

The gate was checked by lowering the threshold to 50 ms for one push: the job failed with 0 failed requests, then passed again at 500 ms.

## Project structure

```
locust-shop-perf/
├── .github/workflows/  # load-test.yml (CI)
├── locustfiles/        # shop_user.py, journey_user.py (users) + load/spike/stress _shape.py
├── target_app/         # Mock shop API (Flask)
├── data/users.csv      # Test accounts (user1-5)
├── tools/              # record_cpu.py (CPU during a run), summarize_run.py (app log + CPU summary)
├── results/            # Generated run output (not committed)
├── requirements.txt    # Pinned Locust + Flask versions
├── run.cmd             # Windows shortcut: .\run load | spike | stress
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



### Baseline (journey under the load profile)

Command, run three times in a row on the same PC with one copy of the app and nothing heavy open:

```powershell
locust -f locustfiles/journey_user.py,locustfiles/load_shape.py --headless --only-summary --csv results/baseline_1
```

The load profile is 20 users for 30 seconds. About 460-470 journeys completed per run, and no request failed in any run.

| Row | Median (ms), runs 1-3 | p95 (ms), runs 1-3 | p95 spread |
|---|---|---|---|
| POST /cart | 64, 62, 69 | 87, 85, 110 | 25 ms |
| GET /products | 110, 100, 110 | 150, 150, 180 | 30 ms |
| GET /products/[id] | 48, 45, 53 | 71, 66, 89 | 23 ms |
| POST /login (20 samples only) | 170, 170, 170 | 210, 230, 450 | 240 ms |
| JOURNEY browse to cart | 1700, 1700, 1800 | 2100, 2100, 2100 | 0 ms |

### What this shows

- On an unchanged system, p95 varies by about 25-30 ms between runs on the single-request rows (runs 1 and 2 agreed within about 5 ms; run 3 was noisier for reasons not investigated). A later change smaller than that is noise. A change well above it is worth investigating, ideally after repeating the run.
- The JOURNEY row is mostly the 0.5-1 s `wait_time` pauses, so it is stable but not sensitive to app changes. Use the request rows to catch regressions and the JOURNEY row to check the whole trip against a requirement.
- Do not use the Aggregated row for this file: the JOURNEY entries are mixed in with fast requests and distort it.
- Whether a number is acceptable depends on a stated requirement. The 500 ms (request) and 3000 ms (journey) limits are placeholders chosen above normal, not requirements.

### Stress finding: two limits on one PC (test tool first, then the app's server)

**What I did.** Ran `.\run stress` (`shop_user.py` + `stress_shape.py`): 100, 200, 300, then 400 users, a new step every 30 seconds, adding 10 users per second, stopping by itself at 120 s. While it ran, `tools/record_cpu.py` recorded CPU once per second and the app logged its own time for every request (`results/app_requests.log`).

**What I saw (Locust).** Median 300 ms, p95 about 8.5 s, max 14 s. No request failed. The run exits with code 1 because p95 is above 500 ms.

**Evidence (server side).**

| Measured by | Median | p95 | Max |
|---|---|---|---|
| Locust (what the user waits) | 300 ms | ~8.5 s | 14 s |
| The app's own log (only the app's work) | ~51 ms | ~132 ms | ~209 ms |

- Requests the app actually received, counted from its log, per 30-second step:

  | Users | Expected (each user sends about 1 request per second) | Received by the app |
  |---|---|---|
  | 100 | ~100/s | ~103/s |
  | 200 | ~200/s | ~187/s |
  | 300 | ~300/s | ~226/s |
  | 400 | ~400/s | ~190/s |

  Up to 200 users the traffic followed the user count. After that it fell behind, and at 400 users it went *down*, to less than half of what 400 users should send.
  The expected rate comes from `wait_time = between(0.5, 1)`: about 0.75 s of pause plus a short request per loop. The first step includes the ramp-up from 0 users.
- Locust's CPU was at about 100% of one core for over a minute. One Locust process can only use one core.
- The whole PC averaged 46% CPU (peak 78%), so the machine itself was not full.

**First conclusion.** The app's code answered every request in well under a second, so most of the 8.5 s was waiting *before* the app's code. Locust's single core was full, which pointed at a load-generator bottleneck: requests waiting inside Locust before being sent, and replies waiting before being read.

#### Follow-up: testing that conclusion (2026-12-17)

If Locust were the only limit, a stronger Locust should push more traffic into the app. Two ways were tried:

| Run | Locust setup | Requests/s received at 100 / 200 / 300 / 400 users | Failures | Notes |
|---|---|---|---|---|
| Original | 1 process, `HttpUser` | 103 / 187 / 226 / 190 | 0 | Locust at ~100% of one core |
| A | 1 master + 2 workers (`.\run stress 2`) | 97 / 145 / 170 / 190 | ~1.2% | No CPU recording |
| B | 1 process, `FastHttpUser` (a faster HTTP client) | 64 / 42 / 58 / 108 | 9.3% | Locust averaged 59% of a core (no longer its limit); whole PC hit 100% |

- **A stronger Locust did not raise the traffic.** At 400 users the app still got about 190 requests per second or fewer.
- **Run B's failures were `ConnectionRefusedError`** (Windows error 10061: the app's server refused the connection) on `/login` and `/products`, plus wrong status codes on `/cart` and `/products/[id]`. The app's own log never sees these, because they never reached its code.
- **The PC was not a clean test bench.** With no test running, the PC was already at about 47% CPU (browsers open). During run B it reached 100%.
- Master/worker mode was unreliable on this Windows PC: in several runs the workers stopped answering the master within seconds and nothing was sent. Those runs are not counted.

**Updated conclusion.**
- In the original run Locust was overloaded, so part of the 8.5 s was the test tool.
- But Locust is not the only limit. When Locust was made faster, the app's server started refusing connections. That points to the app's development web server (Flask's built-in server) turning requests away when its waiting room is full.
- Because the whole PC was also near 100% in that run, this cannot be pinned on the app with certainty.

**Limits and next step.**
- This does **not** show the app can handle 400 users, and it does not give its capacity.
- It is not proven that the app is slow. Its code stays fast (p95 ~132 ms). The suspected limit is the server in front of it, and that is not yet proven.
- Next: run the app with a production web server (for example `waitress`) and run Locust on a second machine, or at least close the browsers. Then repeat the stress run with the CPU recorder on and compare.
- The ~8% connection failures in an early stress run are probably the same refused connections seen in run B. That fits, but it is not confirmed.

## Limitations

The baseline numbers come from a mock app that sleeps for a fixed random time per endpoint, so they show the test setup working and the run-to-run spread, not the performance of a real shop. Only the load profile has a baseline so far.

Locust, the app and the browser share one machine, so very high user counts may reflect the PC's limits rather than the app's.
