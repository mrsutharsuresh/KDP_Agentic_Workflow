#!/usr/bin/env python3
"""Calls the KDPTop REST API when the KDPTop MCP server is not connected. Standard library only.

    python scripts/kdptop.py GET /categories/search q="cozy mystery" limit=5
    python scripts/kdptop.py GET /decision-card node_id=7538396011
    python scripts/kdptop.py POST /kdp/keywords text="Large print word search for seniors"

The key is read from KDPTOP_API_KEY (free key, 10 calls a day: https://kdptop.com/developer).
Prints the JSON answer; on an error prints the API's message to stderr and exits 1.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("KDPTOP_BASE_URL", "https://kdptop.com/api/v1").rstrip("/")


def main(argv):
    if len(argv) < 2 or argv[0].upper() not in ("GET", "POST"):
        print(__doc__, file=sys.stderr)
        return 2
    key = os.environ.get("KDPTOP_API_KEY")
    if not key:
        print("Set KDPTOP_API_KEY (free key: https://kdptop.com/developer)", file=sys.stderr)
        return 2
    method, path = argv[0].upper(), argv[1]
    params = dict(a.split("=", 1) for a in argv[2:] if "=" in a)
    url, data = BASE + path, None
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json", "User-Agent": "kdptop-skill/1.0"}
    if method == "GET":
        if params:
            url += "?" + urllib.parse.urlencode(params)
    else:
        body = {}
        for k, v in params.items():
            try:
                body[k] = json.loads(v)
            except ValueError:
                body[k] = v
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            print(res.read().decode("utf-8"))
            left = res.headers.get("X-RateLimit-Remaining")
            if left is not None:
                print(f"calls left today: {left}", file=sys.stderr)
            return 0
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        try:
            detail = json.loads(text).get("detail")
            text = detail.get("message") if isinstance(detail, dict) else json.dumps(detail)
        except (ValueError, AttributeError):
            pass
        print(f"KDPTop {e.code}: {text}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
