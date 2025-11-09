import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# ------------------------------------------------------------
# 1. Define your confusion matrix and labels
# ------------------------------------------------------------
cm = np.array([[8574, 930],
               [4, 492]])

labels = ["Benign", "DDoS"]  # or replace with your class names

# ------------------------------------------------------------
# 2. Create the heatmap
# ------------------------------------------------------------
plt.figure(figsize=(6, 5))
sns.heatmap(cm,
            annot=True,         # write numbers on boxes
            fmt='d',            # integer format
            cmap='Blues',       # color scheme
            xticklabels=labels,
            yticklabels=labels)

# ------------------------------------------------------------
# 3. Add labels and title
# ------------------------------------------------------------
plt.xlabel("Predicted Label")
plt.ylabel("True Label")
plt.title("Confusion Matrix Heatmap")
plt.tight_layout()
plt.show()
