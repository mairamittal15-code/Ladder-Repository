"""
train_kaggle_model.py

Trains a RandomForestClassifier on the Kaggle DDoS dataset.
Produces evaluation metrics and saves the trained model to model.joblib.

Usage:
    python train_kaggle_model.py
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import LabelEncoder
import joblib
import os

# Path to the downloaded Kaggle dataset
KAGGLE_DATA_PATH = os.path.expanduser(
    "~/.cache/kagglehub/datasets/devendra416/ddos-datasets/versions/1/ddos_balanced/final_dataset.csv"
)

def load_and_prepare_data(path):
    """Load the Kaggle DDoS dataset and prepare features."""
    print(f"Loading data from {path}...")
    df = pd.read_csv(path)
    
    # Drop the first unnamed index column if it exists
    if df.columns[0].startswith('Unnamed'):
        df = df.drop(df.columns[0], axis=1)
    
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"\nLabel distribution:\n{df['Label'].value_counts()}")
    
    # Get all numeric columns (excluding Label and non-numeric identifiers)
    non_feature_cols = ['Label', 'Flow ID', 'Src IP', 'Src Port', 'Dst IP', 'Dst Port', 'Timestamp']
    feature_cols = [col for col in df.columns if col not in non_feature_cols]
    
    # Handle any infinite or missing values
    df[feature_cols] = df[feature_cols].replace([np.inf, -np.inf], np.nan)
    df[feature_cols] = df[feature_cols].fillna(0)
    
    print(f"\nUsing {len(feature_cols)} features for training")
    
    X = df[feature_cols].values
    
    # Encode labels: convert to binary (ddos=1, benign=0)
    le = LabelEncoder()
    y = le.fit_transform(df['Label'].values)
    
    print(f"Label encoding: {dict(zip(le.classes_, le.transform(le.classes_)))}")
    
    return X, y, feature_cols, le


def train_and_eval(X, y, out_path="model.joblib", random_state=42):
    """Train and evaluate the model."""
    print("\nSplitting data into train/test sets...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=random_state, stratify=y
    )
    
    print(f"Training set size: {X_train.shape[0]}")
    print(f"Test set size: {X_test.shape[0]}")
    
    print("\nTraining RandomForestClassifier...")
    clf = RandomForestClassifier(
        n_estimators=100,
        random_state=random_state,
        n_jobs=-1,
        max_depth=20,
        min_samples_split=10
    )
    clf.fit(X_train, y_train)
    
    print("\nEvaluating model...")
    y_pred = clf.predict(X_test)
    y_proba = clf.predict_proba(X_test)[:, 1]
    
    print("\nClassification Report (Test Set):")
    print(classification_report(y_test, y_pred, target_names=['benign', 'ddos']))
    
    print("\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(cm)
    print(f"TN: {cm[0,0]}, FP: {cm[0,1]}, FN: {cm[1,0]}, TP: {cm[1,1]}")
    
    try:
        auc = roc_auc_score(y_test, y_proba)
        print(f"\nROC AUC Score: {auc:.4f}")
    except Exception as e:
        print(f"\nCould not calculate ROC AUC: {e}")
    
    # Cross-validation on training set
    print("\nPerforming 5-fold cross-validation on training set...")
    cv_scores = cross_val_score(clf, X_train, y_train, cv=5, scoring='roc_auc', n_jobs=-1)
    print(f"CV ROC AUC (mean ± std): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
    print(f"CV scores: {cv_scores}")
    
    # Feature importance
    print("\nTop 10 Most Important Features:")
    feature_importance = clf.feature_importances_
    top_indices = np.argsort(feature_importance)[-10:][::-1]
    for idx in top_indices:
        print(f"  Feature {idx}: {feature_importance[idx]:.4f}")
    
    print(f"\nSaving model to {out_path}...")
    joblib.dump(clf, out_path)
    print("Model saved successfully!")
    
    return clf


def main():
    print("=" * 60)
    print("Training DDoS Detection Model on Kaggle Dataset")
    print("=" * 60)
    
    # Load and prepare data
    X, y, feature_cols, label_encoder = load_and_prepare_data(KAGGLE_DATA_PATH)
    
    # Train and evaluate
    clf = train_and_eval(X, y, out_path="model.joblib")
    
    print("\n" + "=" * 60)
    print("Training completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
