"""
generate_dataset.py

Generates a small synthetic dataset of traffic windows for anomaly detection.
Each row represents aggregated features for a short time window (e.g., 1s or 10s):
- timestamp (start of window)
- requests (total number of requests)
- unique_ips (number of unique source IPs)
- avg_req_size (average request body size)
- pct_post (fraction of requests using POST)
- distinct_paths (number of distinct URL paths requested)
- max_requests_from_ip (max requests from a single IP in the window)
- label (0=normal, 1=attack)

This generator mixes normal traffic patterns with injected attack patterns (spikes, single-IP floods, etc.).

Usage:
    python generate_dataset.py --out data.csv --n 2000 --seed 42

"""
import csv
import random
import argparse
from datetime import datetime, timedelta


def generate_row(ts, label):
    # base normal distributions
    if label == 0:
        requests = max(1, int(random.gauss(50, 10)))
        unique_ips = max(1, int(random.gauss(40, 8)))
        avg_req_size = max(10, random.gauss(500, 100))
        pct_post = min(1.0, max(0.0, random.gauss(0.1, 0.05)))
        distinct_paths = max(1, int(random.gauss(20, 5)))
        max_requests_from_ip = max(1, int(random.gauss(3, 2)))
    else:
        # attack patterns: higher request rates, fewer unique IPs (if single-source),
        # or many unique IPs (if distributed), higher max_requests_from_ip
        attack_type = random.choice(["single_ip_flood", "distributed_spike", "slow_post"])
        if attack_type == "single_ip_flood":
            requests = max(100, int(random.gauss(500, 200)))
            unique_ips = max(1, int(random.gauss(5, 3)))
            avg_req_size = max(10, random.gauss(400, 200))
            pct_post = min(1.0, max(0.0, random.gauss(0.05, 0.02)))
            distinct_paths = max(1, int(random.gauss(5, 3)))
            max_requests_from_ip = max(50, int(random.gauss(200, 50)))
        elif attack_type == "distributed_spike":
            requests = max(200, int(random.gauss(1000, 300)))
            unique_ips = max(50, int(random.gauss(500, 200)))
            avg_req_size = max(10, random.gauss(300, 150))
            pct_post = min(1.0, max(0.0, random.gauss(0.1, 0.05)))
            distinct_paths = max(5, int(random.gauss(50, 20)))
            max_requests_from_ip = max(1, int(random.gauss(5, 3)))
        else:  # slow_post
            requests = max(50, int(random.gauss(80, 20)))
            unique_ips = max(10, int(random.gauss(8, 4)))
            avg_req_size = max(2000, random.gauss(5000, 2000))
            pct_post = min(1.0, max(0.0, random.gauss(0.9, 0.05)))
            distinct_paths = max(1, int(random.gauss(10, 5)))
            max_requests_from_ip = max(5, int(random.gauss(10, 5)))

    return {
        "timestamp": ts.isoformat(),
        "requests": int(requests),
        "unique_ips": int(unique_ips),
        "avg_req_size": float(avg_req_size),
        "pct_post": float(pct_post),
        "distinct_paths": int(distinct_paths),
        "max_requests_from_ip": int(max_requests_from_ip),
        "label": int(label),
    }


def generate_dataset(n=2000, attack_frac=0.1, seed=None):
    if seed is not None:
        random.seed(seed)

    rows = []
    start = datetime.utcnow()
    for i in range(n):
        ts = start + timedelta(seconds=i)
        # decide label
        if random.random() < attack_frac:
            label = 1
        else:
            label = 0
        row = generate_row(ts, label)
        rows.append(row)
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="data.csv")
    p.add_argument("--n", type=int, default=2000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--attack-frac", type=float, default=0.1)
    args = p.parse_args()

    rows = generate_dataset(n=args.n, attack_frac=args.attack_frac, seed=args.seed)
    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "requests", "unique_ips", "avg_req_size", "pct_post", "distinct_paths", "max_requests_from_ip", "label"]) 
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"Wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
