"""
AI Model Testing Script (Scikit-learn)
-------------------------------------
This script loads a trained model, tests it on a dataset,
and reports performance metrics.
"""

import pandas as pd
import joblib
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# ========== 1. Load the trained model ==========
# Make sure your trained model file (e.g. model.pkl) is in the same folder
model = joblib.load("model.joblib")

# ========== 2. Load the test dataset ==========
# Replace 'test_data.csv' with your dataset file path
data = pd.read_csv("realistic_data.csv")

# Separate features and labels — adjust the label column name if needed
X_test = data.drop(columns=["Label"])   # all columns except the label
y_test = data["Label"]                  # the label column

# ========== 3. Make predictions ==========
y_pred = model.predict(X_test)

# ========== 4. Evaluate the model ==========
accuracy = accuracy_score(y_test, y_pred)
print(f"\n✅ Model Accuracy: {accuracy:.4f}\n")

print("📊 Classification Report:")
print(classification_report(y_test, y_pred))

# ========== 5. Visualize results ==========
cm = confusion_matrix(y_test, y_pred)
plt.figure(figsize=(6,4))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False)
plt.title("Confusion Matrix")
plt.xlabel("Predicted Label")
plt.ylabel("True Label")
plt.tight_layout()
plt.show()

print("\n✅ Testing complete.")
