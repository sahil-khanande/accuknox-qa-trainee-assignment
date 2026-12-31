#!/usr/bin/env python3
"""
Problem Statement 2, Objective 1: System Health Monitoring Script.

Monitors CPU usage, memory usage, disk space and running processes on a
Linux system. If any metric exceeds its threshold, an alert is printed to
the console and appended to a log file.

Usage:
    python3 system_health_monitor.py [--cpu 80] [--memory 85] [--disk 90]
                                     [--log health_alerts.log] [--watch 60]

No third-party packages required (reads /proc and uses shutil/os).
"""

import argparse
import os
import shutil
import sys
import time
from datetime import datetime


def cpu_usage_percent(interval=0.5):
    """CPU usage % measured over a short interval from /proc/stat."""
    def read_stat():
        with open("/proc/stat") as f:
            parts = f.readline().split()[1:]
        values = list(map(int, parts))
        idle = values[3] + values[4]  # idle + iowait
        total = sum(values)
        return idle, total

    idle1, total1 = read_stat()
    time.sleep(interval)
    idle2, total2 = read_stat()
    total_delta = total2 - total1
    if total_delta == 0:
        return 0.0
    return round(100.0 * (1 - (idle2 - idle1) / total_delta), 1)


def memory_usage_percent():
    """Memory usage % from /proc/meminfo (MemTotal vs MemAvailable)."""
    info = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, _, rest = line.partition(":")
            info[key.strip()] = int(rest.split()[0])  # kB
    total = info["MemTotal"]
    available = info.get("MemAvailable", info.get("MemFree", 0))
    return round(100.0 * (1 - available / total), 1)


def disk_usage_percent(path="/"):
    usage = shutil.disk_usage(path)
    return round(100.0 * usage.used / usage.total, 1)


def running_process_count():
    return sum(1 for name in os.listdir("/proc") if name.isdigit())


def check(thresholds):
    metrics = {
        "CPU": cpu_usage_percent(),
        "Memory": memory_usage_percent(),
        "Disk": disk_usage_percent(),
    }
    processes = running_process_count()
    alerts = [
        f"ALERT: {name} usage {value}% exceeds threshold {thresholds[name]}%"
        for name, value in metrics.items()
        if value > thresholds[name]
    ]
    return metrics, processes, alerts


def main():
    parser = argparse.ArgumentParser(description="Linux system health monitor")
    parser.add_argument("--cpu", type=float, default=80, help="CPU alert threshold %%")
    parser.add_argument("--memory", type=float, default=85, help="Memory alert threshold %%")
    parser.add_argument("--disk", type=float, default=90, help="Disk alert threshold %%")
    parser.add_argument("--log", default="health_alerts.log", help="Alert log file")
    parser.add_argument("--watch", type=int, default=0,
                        help="Repeat every N seconds (0 = run once)")
    args = parser.parse_args()
    thresholds = {"CPU": args.cpu, "Memory": args.memory, "Disk": args.disk}

    while True:
        metrics, processes, alerts = check(thresholds)
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{stamp}] CPU {metrics['CPU']}% | Memory {metrics['Memory']}% | "
              f"Disk {metrics['Disk']}% | Processes {processes}")
        for alert in alerts:
            line = f"[{stamp}] {alert}"
            print(line)
            with open(args.log, "a") as log:
                log.write(line + "\n")
        if not alerts:
            print("Status: OK — all metrics within thresholds.")
        if args.watch <= 0:
            return 1 if alerts else 0
        time.sleep(args.watch)


if __name__ == "__main__":
    sys.exit(main())
