"""
parse_access_logs.py

Parses Nginx/Apache combined access logs and aggregates features per time window
that match the model's expected features. Input: access log file. Output: CSV
of windowed features.

Example Nginx log format (combined):
    '$remote_addr - $remote_user [$time_local] "$request" '
    '$status $body_bytes_sent "$http_referer" "$http_user_agent"'

Usage:
    python parse_access_logs.py --in access.log --out windows.csv --window 10

Notes:
- This is a simple parser intended as a starting point. For production use,
  consider using existing log parsers (GoAccess, Fluent Bit, or Logstash) and
  ship structured logs.
"""
import argparse
import re
from datetime import datetime
from collections import defaultdict
import csv

LOG_PATTERN = re.compile(r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<req>[^\"]+)" (?P<status>\d{3}) (?P<size>\d+|-) "(?P<ref>[^\"]*)" "(?P<ua>[^\"]*)"')
TIME_FORMAT = "%d/%b/%Y:%H:%M:%S %z"

FEATURES = ["window_start", "requests", "unique_ips", "avg_req_size", "pct_post", "distinct_paths", "max_requests_from_ip"]


def parse_line(line):
    m = LOG_PATTERN.match(line)
    if not m:
        return None
    gd = m.groupdict()
    # parse time
    try:
        ts = datetime.strptime(gd["time"], TIME_FORMAT)
    except Exception:
        return None
    # parse request
    req_parts = gd["req"].split()
    if len(req_parts) < 2:
        method = "GET"
        path = "/"
    else:
        method = req_parts[0]
        path = req_parts[1]
    size = int(gd["size"]) if gd["size"] != "-" else 0
    return {
        "ip": gd["ip"],
        "ts": ts,
        "method": method,
        "path": path,
        "size": size,
        "status": int(gd["status"]),
    }


def aggregate_windows(parsed_lines, window_seconds=10):
    # bucket by window start timestamp (seconds)
    windows = defaultdict(list)
    min_ts = None
    for p in parsed_lines:
        if min_ts is None:
            min_ts = p["ts"]
        delta = int((p["ts"] - min_ts).total_seconds())
        win = (delta // window_seconds) * window_seconds
        windows[win].append(p)

    rows = []
    for win_start, items in sorted(windows.items()):
        requests = len(items)
        ips = set([it["ip"] for it in items])
        avg_req_size = sum(it["size"] for it in items) / requests if requests else 0
        pct_post = sum(1 for it in items if it["method"] == "POST") / requests if requests else 0
        distinct_paths = len(set(it["path"] for it in items))
        # max requests from a single IP
        counts = defaultdict(int)
        for it in items:
            counts[it["ip"]] += 1
        max_requests_from_ip = max(counts.values()) if counts else 0
        rows.append({
            "window_start": win_start,
            "requests": requests,
            "unique_ips": len(ips),
            "avg_req_size": avg_req_size,
            "pct_post": pct_post,
            "distinct_paths": distinct_paths,
            "max_requests_from_ip": max_requests_from_ip,
        })
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="infile", required=True)
    p.add_argument("--out", dest="outfile", default="windows.csv")
    p.add_argument("--window", type=int, default=10)
    args = p.parse_args()

    parsed = []
    with open(args.infile, "r") as f:
        for line in f:
            r = parse_line(line)
            if r:
                parsed.append(r)
    rows = aggregate_windows(parsed, window_seconds=args.window)
    with open(args.outfile, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FEATURES)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"Wrote {len(rows)} windows to {args.outfile}")

if __name__ == "__main__":
    main()
