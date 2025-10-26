"""
generate_realistic_dataset.py

Generates a more realistic synthetic dataset for traffic anomaly detection.
Features and labels are similar to the simple generator but this script adds:
- diurnal traffic pattern (sinusoidal baseline)
- random bursts and slow growth
- low-and-slow attacks (small, sustained increases)
- blended attacks (synthetic distributed spikes mixed with background)

Usage:
    python generate_realistic_dataset.py --out realistic_data.csv --n 10000 --attack-frac 0.05

"""
import csv
import random
import argparse
from datetime import datetime, timedelta
import math

FEATURES = ["timestamp", "requests", "unique_ips", "avg_req_size", "pct_post", "distinct_paths", "max_requests_from_ip", "label"]


def diurnal_baseline(i, period=86400):
    # i is seconds since start; produce a multiplier >= 0.3 and <= 1.7
    # using a sinusoidal day-night pattern
    phase = (i % period) / period * 2 * math.pi
    return 1.0 + 0.7 * math.sin(phase - math.pi/2)


def base_normal(i):
    mult = diurnal_baseline(i)
    requests = max(1, int(random.gauss(40, 8) * mult))
    unique_ips = max(1, int(random.gauss(30, 6) * mult))
    avg_req_size = max(50, random.gauss(500, 150))
    pct_post = min(1.0, max(0.0, random.gauss(0.12, 0.04)))
    distinct_paths = max(1, int(random.gauss(15, 4) * mult))
    max_requests_from_ip = max(1, int(random.gauss(4, 2)))
    return {
        "requests": int(requests),
        "unique_ips": int(unique_ips),
        "avg_req_size": float(avg_req_size),
        "pct_post": float(pct_post),
        "distinct_paths": int(distinct_paths),
        "max_requests_from_ip": int(max_requests_from_ip),
    }


def inject_low_and_slow(window, intensity=1.5, duration=300):
    # slowly ramp requests over `duration` windows
    # we'll simulate by multiplying requests by intensity for some windows
    window["requests"] = int(window["requests"] * intensity)
    window["unique_ips"] = max(1, int(window["unique_ips"] * 0.9))
    window["max_requests_from_ip"] = max(window["max_requests_from_ip"], int(10 * intensity))
    return window


def inject_single_ip_flood(window):
    window["requests"] = max(window["requests"], int(random.gauss(800, 200)))
    window["unique_ips"] = max(1, int(random.gauss(5, 3)))
    window["max_requests_from_ip"] = max(window["max_requests_from_ip"], int(random.gauss(400, 100)))
    window["distinct_paths"] = max(1, int(window["distinct_paths"] * 0.2))
    return window


def inject_distributed_spike(window):
    window["requests"] = max(window["requests"], int(random.gauss(1200, 300)))
    window["unique_ips"] = max(window["unique_ips"], int(random.gauss(300, 100)))
    window["max_requests_from_ip"] = max(window["max_requests_from_ip"], int(random.gauss(5, 3)))
    window["distinct_paths"] = max(window["distinct_paths"], int(random.gauss(80, 30)))
    return window


def generate_realistic(n=10000, attack_frac=0.05, seed=None):
    if seed is not None:
        random.seed(seed)

    rows = []
    start = datetime.utcnow()
    i = 0
    # we'll model a timeline and occasionally insert attacks
    while i < n:
        ts = start + timedelta(seconds=i)
        base = base_normal(i)
        label = 0

        # chance to insert a short burst (benign spike) or attack
        if random.random() < 0.01:
            # short benign burst (e.g., viral content)
            factor = random.uniform(1.5, 3.0)
            base["requests"] = int(base["requests"] * factor)
            base["unique_ips"] = int(base["unique_ips"] * min(5, factor))
            label = 0
        if random.random() < attack_frac:
            label = 1
            atype = random.choices(["single_ip_flood", "distributed_spike", "low_and_slow"], [0.3, 0.4, 0.3])[0]
            if atype == "single_ip_flood":
                base = inject_single_ip_flood(base)
            elif atype == "distributed_spike":
                base = inject_distributed_spike(base)
            else:
                base = inject_low_and_slow(base)

        rows.append({
            "timestamp": ts.isoformat(),
            "requests": base["requests"],
            "unique_ips": base["unique_ips"],
            "avg_req_size": base["avg_req_size"],
            "pct_post": base["pct_post"],
            "distinct_paths": base["distinct_paths"],
            "max_requests_from_ip": base["max_requests_from_ip"],
            "label": int(label),
        })
        i += 1
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="realistic_data.csv")
    p.add_argument("--n", type=int, default=10000)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--attack-frac", type=float, default=0.05)
    args = p.parse_args()

    rows = generate_realistic(n=args.n, attack_frac=args.attack_frac, seed=args.seed)
    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FEATURES)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"Wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
