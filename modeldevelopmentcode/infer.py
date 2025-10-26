"""
infer.py

Loads a saved model (`model.joblib`) and scores a CSV of feature windows.
Outputs predictions and probabilities to stdout or an output CSV.

Usage:
    python infer.py --model model.joblib --in windows.csv --out scored.csv --threshold 0.5

"""
import argparse
import pandas as pd
import joblib

FEATURES = ["requests", "unique_ips", "avg_req_size", "pct_post", "distinct_paths", "max_requests_from_ip"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="model.joblib")
    p.add_argument("--in", dest="infile", required=True)
    p.add_argument("--out", dest="outfile", default=None)
    p.add_argument("--threshold", type=float, default=0.5)
    args = p.parse_args()

    clf = joblib.load(args.model)
    df = pd.read_csv(args.infile)
    X = df[FEATURES].values
    probs = clf.predict_proba(X)[:, 1]
    preds = (probs >= args.threshold).astype(int)

    df_out = df.copy()
    df_out["attack_prob"] = probs
    df_out["predicted_label"] = preds

    if args.outfile:
        df_out.to_csv(args.outfile, index=False)
        print(f"Wrote scored rows to {args.outfile}")
    else:
        print(df_out[[*FEATURES, "attack_prob", "predicted_label"].head(10)])


if __name__ == "__main__":
    main()
