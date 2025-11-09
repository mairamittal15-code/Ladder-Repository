import pandas as pd
import joblib
import os

from sklearn.metrics import classification_report, confusion_matrix

# ------------------------------------------------------------
# CONFIG — change these if needed
# ------------------------------------------------------------
MODEL_PATH = "model.joblib"
DATA_PATH = "data.csv"
LABEL_CANDIDATES = ["Label", "label", "Attack", "attack", "Class", "class"]

print("[STEP 0] Starting test script...")

# ------------------------------------------------------------
# 1) LOAD MODEL
# ------------------------------------------------------------
print(f"[STEP 1] Checking model at: {MODEL_PATH}")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"[ERROR] model file not found at {MODEL_PATH}")

print("[STEP 1] Loading model ...")
model = joblib.load(MODEL_PATH)
print("[STEP 1] Model loaded ✅")

# ------------------------------------------------------------
# 2) LOAD DATA
# ------------------------------------------------------------
print(f"[STEP 2] Checking dataset at: {DATA_PATH}")
if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(f"[ERROR] data file not found at {DATA_PATH}")

print("[STEP 2] Loading CSV (this is where it can look 'stuck' if file is big) ...")
df = pd.read_csv(DATA_PATH)
print("[STEP 2] CSV loaded ✅")
print(f"[STEP 2] Data shape: {df.shape}")
print(f"[STEP 2] First 5 columns: {list(df.columns)[:5]}")

# ------------------------------------------------------------
# 3) FIND LABEL COLUMN
# ------------------------------------------------------------
label_col = None
for c in LABEL_CANDIDATES:
    if c in df.columns:
        label_col = c
        break

if label_col is None:
    print("[STEP 3] Available columns:", list(df.columns))
    raise ValueError("[ERROR] Could not find label column. Add it to LABEL_CANDIDATES.")

print(f"[STEP 3] Using label column: {label_col}")

# ------------------------------------------------------------
# 4) SPLIT X / y
# ------------------------------------------------------------
y_true = df[label_col]
X = df.drop(columns=[label_col])
print(f"[STEP 4] Feature shape before cleaning: {X.shape}")

# ------------------------------------------------------------
# 5) FORCE NUMERIC + DROP BAD COLS
# ------------------------------------------------------------
print("[STEP 5] Forcing all columns to numeric (non-numerics -> NaN) ...")
X_num = X.apply(pd.to_numeric, errors="coerce")

# drop fully-NaN columns
all_nan_cols = X_num.columns[X_num.isna().all()].tolist()
if all_nan_cols:
    print(f"[STEP 5] Dropping fully non-numeric columns: {all_nan_cols}")
    X_num = X_num.drop(columns=all_nan_cols)
else:
    print("[STEP 5] No fully non-numeric columns to drop.")

# drop rows with NaN
rows_before = X_num.shape[0]
X_num = X_num.dropna(axis=0)
rows_after = X_num.shape[0]
if rows_after < rows_before:
    print(f"[STEP 5] Dropped {rows_before - rows_after} rows containing NaNs.")
else:
    print("[STEP 5] No rows dropped for NaNs.")

# align y
y_true = y_true.loc[X_num.index]

print(f"[STEP 5] Feature shape AFTER cleaning: {X_num.shape}")

# extra safety: check it's not empty
if X_num.shape[0] == 0:
    raise ValueError("[ERROR] After cleaning, no rows are left. Your CSV may be mostly non-numeric.")

if X_num.shape[1] == 0:
    raise ValueError("[ERROR] After cleaning, no columns are left. Your CSV may be all strings / IDs.")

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
# 8) SAVE
# ------------------------------------------------------------
out_path = "model_predictions.csv"
pd.DataFrame({"Actual": y_true, "Predicted": y_pred}).to_csv(out_path, index=False)
print(f"\n[STEP 8] Saved predictions to {out_path} ✅")
print("[DONE] ✅")
