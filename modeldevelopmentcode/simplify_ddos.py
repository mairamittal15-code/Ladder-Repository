"""
DDoS Dataset – Simplification + Baseline Model Template (Aggressive non-numeric drop)
------------------------------------------------------------------------------------
This version FORCE-converts all feature columns to numeric and drops anything
that can't be converted (like flow IDs: 172.31...-...).
"""

import os
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.feature_selection import VarianceThreshold

# ------------------------------------------------------------
# 0. CONFIG
# ------------------------------------------------------------
DATA_PATH = "final_dataset.csv"   # change if needed
SAMPLE_FRAC = 0.15
TARGET_COLS = ["Label", "label", "Attack", "attack", "Class", "class"]
SIMPLIFIED_OUT = "ddos_simplified.csv"

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------
if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(f"Could not find {DATA_PATH}")

print(f"[INFO] Loading data from {DATA_PATH} ...")
df = pd.read_csv(DATA_PATH)
print("[INFO] Original shape:", df.shape)

# ------------------------------------------------------------
# 2. FIND LABEL COLUMN
# ------------------------------------------------------------
label_col = None
for c in TARGET_COLS:
    if c in df.columns:
        label_col = c
        break

if label_col is None:
    print("Available columns:", list(df.columns))
    raise ValueError("Could not find a label column automatically.")

print(f"[INFO] Using '{label_col}' as the label column.")

# ------------------------------------------------------------
# 3. OPTIONAL SAMPLING
# ------------------------------------------------------------
if SAMPLE_FRAC < 1.0:
    df = df.sample(frac=SAMPLE_FRAC, random_state=42).reset_index(drop=True)
    print("[INFO] Sampled shape:", df.shape)

# ------------------------------------------------------------
# 4. DROP UNNAMED
# ------------------------------------------------------------
unnamed = [c for c in df.columns if c.lower().startswith("unnamed")]
if unnamed:
    print(f"[INFO] Dropping unnamed columns: {unnamed}")
    df = df.drop(columns=unnamed)

# ------------------------------------------------------------
# 5. REPLACE INF / DROP NA ROWS (first pass)
# ------------------------------------------------------------
df = df.replace([np.inf, -np.inf], np.nan)
df = df.dropna(subset=[label_col])  # make sure label is not NaN

# ------------------------------------------------------------
# 6. SPLIT X / y
# ------------------------------------------------------------
X = df.drop(columns=[label_col])
y = df[label_col]

print("[INFO] Before numeric coercion, feature shape:", X.shape)

# ------------------------------------------------------------
# 7. 🔥 AGGRESSIVE: FORCE TO NUMERIC
#    Anything like '172.31.69.25-...' will become NaN
# ------------------------------------------------------------
X_num = X.apply(pd.to_numeric, errors="coerce")

# Drop columns that became entirely NaN (i.e. fully non-numeric like flow-id)
all_nan_cols = X_num.columns[X_num.isna().all()].tolist()
if all_nan_cols:
    print(f"[INFO] Dropping fully non-numeric columns: {all_nan_cols}")
    X_num = X_num.drop(columns=all_nan_cols)

# Now drop rows that still have NaNs (from partial conversion)
rows_before = X_num.shape[0]
X_num = X_num.dropna(axis=0)
rows_after = X_num.shape[0]
if rows_before != rows_after:
    print(f"[INFO] Dropped {rows_before - rows_after} rows after numeric coercion")

# We also need to align y with the rows we kept
y = y.loc[X_num.index]

print("[INFO] After numeric coercion, feature shape:", X_num.shape)

# ------------------------------------------------------------
# 8. REMOVE LOW-VARIANCE FEATURES
# ------------------------------------------------------------
vt = VarianceThreshold(threshold=0.0)
X_vt = vt.fit_transform(X_num)
kept_cols = X_num.columns[vt.get_support()]
X_num = pd.DataFrame(X_vt, columns=kept_cols)
print("[INFO] After VarianceThreshold:", X_num.shape)

# ------------------------------------------------------------
# 9. SCALE
# ------------------------------------------------------------
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X_num)

# ------------------------------------------------------------
# 10. FEATURE IMPORTANCE
# ------------------------------------------------------------
print("[INFO] Running a quick RandomForest to rank features ...")
rf_tmp = RandomForestClassifier(n_estimators=80, random_state=42, n_jobs=-1)
rf_tmp.fit(X_scaled, y)

importances = rf_tmp.feature_importances_
TOP_K = min(20, X_num.shape[1])
top_idx = np.argsort(importances)[-TOP_K:]
top_features = X_num.columns[top_idx].tolist()

print(f"[INFO] Top {TOP_K} features:")
for f in reversed(top_features):
    print("   ", f)

X_small = X_num[top_features]

# ------------------------------------------------------------
# 11. TRAIN / TEST SPLIT
# --------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X_small, y, test_size=0.25, random_state=42, stratify=y
)

# ------------------------------------------------------------
# 11. TRAIN A BASELINE MODEL
# ------------------------------------------------------------
clf = RandomForestClassifier(n_estimators=150, random_state=42, n_jobs=-1)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)

print("\n[RESULTS] Classification report:")
print(classification_report(y_test, y_pred))

print("[RESULTS] Confusion matrix:")
print(confusion_matrix(y_test, y_pred))

# ------------------------------------------------------------
# 12. SAVE SIMPLIFIED DATASET
# ------------------------------------------------------------
df_simplified = pd.concat([X_small, y], axis=1)
df_simplified.to_csv(SIMPLIFIED_OUT, index=False)
print(f"\n[INFO] Saved simplified dataset to: {SIMPLIFIED_OUT}")
print("[INFO] Final simplified shape:", df_simplified.shape)