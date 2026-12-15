#!/usr/bin/env python3
"""Перевірка доступності сервісу за адресою `<base_url>/health`.

Повертає код завершення 0 при HTTP 200 та 1 у будь-якому іншому випадку.
"""

from __future__ import annotations

import sys
import urllib.error
import urllib.request


def main() -> int:
    if len(sys.argv) < 2:
        print("Використання: python3 tools/healthcheck.py http://127.0.0.1:8000", file=sys.stderr)
        return 1

    base = sys.argv[1].rstrip("/")
    url = f"{base}/health"
    try:
        with urllib.request.urlopen(url, timeout=3) as response:
            return 0 if response.status == 200 else 1
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError):
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
