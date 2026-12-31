#!/usr/bin/env python3
"""
Problem Statement 2, Objective 4: Application Health Checker.

Checks whether an application is 'up' or 'down' by inspecting the HTTP
status code of a URL. 2xx/3xx = up; 4xx/5xx, timeouts and connection
errors = down.

Usage:
    python3 app_health_checker.py https://example.com
    python3 app_health_checker.py http://localhost:4499 --watch 30 --retries 3

Exit code 0 when up, 1 when down (CI/monitoring friendly).
No third-party packages required.
"""

import argparse
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime


def check_url(url, timeout=5):
    """Return (is_up, detail)."""
    request = urllib.request.Request(url, headers={"User-Agent": "health-checker/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            code = response.status
        return 200 <= code < 400, f"HTTP {code}"
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code} {e.reason}"
    except urllib.error.URLError as e:
        return False, f"connection error: {e.reason}"
    except TimeoutError:
        return False, f"timeout after {timeout}s"


def main():
    parser = argparse.ArgumentParser(description="Application uptime health checker")
    parser.add_argument("url", help="URL to check, e.g. http://localhost:4499")
    parser.add_argument("--timeout", type=float, default=5, help="Request timeout seconds")
    parser.add_argument("--retries", type=int, default=1,
                        help="Attempts before declaring down")
    parser.add_argument("--watch", type=int, default=0,
                        help="Repeat every N seconds (0 = run once)")
    args = parser.parse_args()

    while True:
        is_up, detail = False, ""
        for attempt in range(1, args.retries + 1):
            is_up, detail = check_url(args.url, args.timeout)
            if is_up:
                break
            if attempt < args.retries:
                time.sleep(2)
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = "UP" if is_up else "DOWN"
        print(f"[{stamp}] {args.url} is {status} ({detail})")
        if args.watch <= 0:
            return 0 if is_up else 1
        time.sleep(args.watch)


if __name__ == "__main__":
    sys.exit(main())
