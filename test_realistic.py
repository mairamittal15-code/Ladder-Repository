import os
import pandas as pd
import joblib
from sklearn.metrics import classification_report, confusion_matrix

# ------------------------------------------------------------
# CONFIG
# ------------------------------------------------------------
MODEL_PATH = "model.joblib"
DATA_PATH = "realistic_data.csv"
LABEL_CANDIDATES = ["Label", "label", "Attack", "attack", "Class", "class"]

print("[STEP 0] Starting test on realistic_data.csv")

# ------------------------------------------------------------
# 1) LOAD MODEL
# ------------------------------------------------------------
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"[ERROR] model not found at: {MODEL_PATH}")
print(f"[STEP 1] Loading model from {MODEL_PATH} ...")
model = joblib.load(MODEL_PATH)
print("[STEP 1] Model loaded ✅")

# ------------------------------------------------------------
# 2) LOAD DATA
# ------------------------------------------------------------
if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(f"[ERROR] dataset not found at: {DATA_PATH}")
print(f"[STEP 2] Loading dataset from {DATA_PATH} ...")
df = pd.read_csv(DATA_PATH)
print("[STEP 2] Dataset loaded ✅")
print("[STEP 2] Shape:", df.shape)
print("[STEP 2] Columns (first 10):", list(df.columns)[:10])

# ------------------------------------------------------------
# 3) FIND LABEL COLUMN
# ------------------------------------------------------------
label_col = None
for c in LABEL_CANDIDATES:
    if c in df.columns:
        label_col = c
        break

if label_col is None:
    print("[STEP 3] Columns available:", list(df.columns))
    raise ValueError("[ERROR] Could not find a label column. Add its name to LABEL_CANDIDATES.")

print(f"[STEP 3] Using label column: {label_col}")

# ------------------------------------------------------------
# 4) SPLIT X / y
# ------------------------------------------------------------
y_true = df[label_col]
X = df.drop(columns=[label_col])
print("[STEP 4] Features before cleaning:", X.shape)

# ------------------------------------------------------------
# 5) AGGRESSIVE CLEANING: force numeric
# ------------------------------------------------------------
print("[STEP 5] Converting all feature columns to numeric (bad values -> NaN) ...")
X_num = X.apply(pd.to_numeric, errors="coerce")

# drop fully-NaN columns (likely flow-id/IP/etc.)
drop_cols = X_num.columns[X_num.isna().all()].tolist()
if drop_cols:
    print(f"[STEP 5] Dropping fully non-numeric columns: {drop_cols}")
    X_num = X_num.drop(columns=drop_cols)

# drop rows that still have NaNs
rows_before = X_num.shape[0]
X_num = X_num.dropna(axis=0)
rows_after = X_num.shape[0]
if rows_after < rows_before:
    print(f"[STEP 5] Dropped {rows_before - rows_after} rows with NaNs after coercion.")

# align labels
y_true = y_true.loc[X_num.index]

print("[STEP 5] Features after cleaning:", X_num.shape)

if X_num.shape[0] == 0:
    raise ValueError("[ERROR] After cleaning, no rows left to test on.")
if X_num.shape[1] == 0:
    raise ValueError("[ERROR] After cleaning, no numeric columns left. Check your CSV.")

# ------------------------------------------------------------
# 6) PREDICT
# ------------------------------------------------------------
print("[STEP 6] Running predictions ...")
y_pred = model.predict(X_num)
print("[STEP 6] Predictions done ✅")

# ------------------------------------------------------------
# 7) METRICS
# ------------------------------------------------------------
print("\n[STEP 7] Classification report:")
print(classification_report(y_true, y_pred))

print("[STEP 7] Confusion matrix:")
print(confusion_matrix(y_true, y_pred))

# ------------------------------------------------------------
# 8) SAVE PREDICTIONS
# ------------------------------------------------------------
out_path = "realistic_predictions.csv"
pd.DataFrame({"Actual": y_true, "Predicted": y_pred}).to_csv(out_path, index=False)
print(f"\n[STEP 8] Saved predictions to {out_path} ✅")
print("[DONE] ✅")
