#!/usr/bin/env python3
"""
model_wrapper.py

Simple CLI that loads a scikit-learn model saved as `model.joblib` and scores
an input CSV of feature windows. Writes an output CSV with attack_prob and
predicted_label.

Usage:
    python model_wrapper.py --model model.joblib --in windows.csv --out predictions.csv --threshold 0.5
"""
import argparse
import joblib
import pandas as pd

FEATURES = ["requests", "unique_ips", "avg_req_size", "pct_post", "distinct_paths", "max_requests_from_ip"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="model.joblib")
    p.add_argument("--in", dest="infile", required=True)
    p.add_argument("--out", dest="outfile", default="predictions.csv")
    p.add_argument("--threshold", type=float, default=0.5)
    args = p.parse_args()

    clf = joblib.load(args.model)
    df = pd.read_csv(args.infile)

    if not all(f in df.columns for f in FEATURES):
        missing = [f for f in FEATURES if f not in df.columns]
        raise SystemExit(f"Error: missing required feature columns: {missing}")

    X = df[FEATURES].values
    probs = clf.predict_proba(X)[:, 1]
    preds = (probs >= args.threshold).astype(int)

    df_out = df.copy()
    df_out["attack_prob"] = probs
    df_out["predicted_label"] = preds
    df_out.to_csv(args.outfile, index=False)
    print(f"Wrote predictions to {args.outfile}")


if __name__ == "__main__":
    main()
