"""
Record CPU usage once per second while a load test runs.

Writes results/cpu.csv with one row per second:
  time          wall-clock time (same clock as results/app_requests.log)
  app_cpu       CPU of the target app. 100 = one full core, 200 = two cores.
  locust_cpu    CPU of Locust itself, same scale.
  pc_cpu        whole-PC CPU, 0-100.

Run it in its own terminal BEFORE the load test, stop it with Ctrl+C afterwards:
  python tools/record_cpu.py
It uses psutil, which Locust already installs.
"""
import csv
import time
from datetime import datetime
from pathlib import Path

import psutil

OUT_FILE = Path(__file__).parent.parent / "results" / "cpu.csv"


def matches(proc, names):
    """True if one word of the process's command line is exactly one of these file names."""
    for word in proc.info["cmdline"] or []:
        if Path(word).name.lower() in names:
            return True
    return False


def refresh(known, names):
    """Add any newly started process for this program to 'known' (a dict pid -> process)."""
    for proc in psutil.process_iter(["cmdline"]):
        if proc.pid not in known and matches(proc, names):
            known[proc.pid] = proc
            proc.cpu_percent(None)  # first reading is always 0, so prime it now


def total_cpu(known):
    """Add up CPU of all matching processes (Windows starts Locust through a launcher)."""
    total = 0.0
    for pid, proc in list(known.items()):
        try:
            total += proc.cpu_percent(None)
        except psutil.NoSuchProcess:
            del known[pid]
    return total


OUT_FILE.parent.mkdir(exist_ok=True)
print(f"Recording to {OUT_FILE}  (Ctrl+C to stop)")

with open(OUT_FILE, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["time", "app_cpu", "locust_cpu", "pc_cpu"])
    app_procs, locust_procs = {}, {}
    tick = 0
    try:
        while True:
            if tick % 3 == 0:  # scanning every process is slow, so look for new ones every 3 s
                refresh(app_procs, ("app.py",))
                refresh(locust_procs, ("locust", "locust.exe"))
            tick += 1
            time.sleep(1)
            writer.writerow([
                datetime.now().strftime("%H:%M:%S"),
                round(total_cpu(app_procs)),
                round(total_cpu(locust_procs)),
                round(psutil.cpu_percent()),
            ])
            file.flush()
    except KeyboardInterrupt:
        print("Stopped.")
