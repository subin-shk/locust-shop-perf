"""
Print a short summary of the server-side evidence from the last run.

Reads results/app_requests.log (written by the target app) and results/cpu.csv
(written by tools/record_cpu.py). Either file may be missing.

  python tools/summarize_run.py
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

RESULTS = Path(__file__).parent.parent / "results"


def percentile(sorted_values, fraction):
    """The value that 'fraction' of the list is at or below (0.95 = p95)."""
    index = min(len(sorted_values) - 1, int(len(sorted_values) * fraction))
    return sorted_values[index]


def summarize_app_log():
    log_file = RESULTS / "app_requests.log"
    if not log_file.exists():
        print("No app_requests.log found.")
        return
    times = defaultdict(list)  # "GET /products" -> [ms, ms, ...]
    for line in log_file.read_text().splitlines():
        match = re.match(r"\S+ (\S+) (\S+) (\d+) (\d+)ms", line)
        if match:
            method, path, status, ms = match.groups()
            if path.startswith("/products/"):
                path = "/products/[id]"  # group ids together, like name= in Locust
            times[f"{method} {path}"].append(int(ms))

    print("APP'S OWN TIMING (ms the app spent, excluding any waiting before it)")
    print(f"{'request':<22}{'count':>7}{'median':>8}{'p95':>6}{'max':>6}")
    for name, values in sorted(times.items()):
        values.sort()
        print(f"{name:<22}{len(values):>7}{percentile(values, 0.5):>8}"
              f"{percentile(values, 0.95):>6}{values[-1]:>6}")


def summarize_cpu():
    cpu_file = RESULTS / "cpu.csv"
    if not cpu_file.exists():
        print("\nNo cpu.csv found (run tools/record_cpu.py during the test).")
        return
    with open(cpu_file) as file:
        rows = list(csv.DictReader(file))
    # Ignore the idle seconds before and after the test.
    active = [r for r in rows if int(r["app_cpu"]) > 0 or int(r["locust_cpu"]) > 0]
    if not active:
        print("\ncpu.csv has no active seconds.")
        return

    print(f"\nCPU DURING THE TEST ({len(active)} active seconds; 100 = one full core)")
    print(f"{'who':<12}{'average':>8}{'peak':>6}")
    for label, column in [("app", "app_cpu"), ("locust", "locust_cpu"), ("whole PC", "pc_cpu")]:
        values = [int(r[column]) for r in active]
        print(f"{label:<12}{round(sum(values) / len(values)):>8}{max(values):>6}")
    print("(whole PC is 0-100 across all cores)")


summarize_app_log()
summarize_cpu()
