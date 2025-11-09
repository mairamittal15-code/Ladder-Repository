import matplotlib.pyplot as plt
import numpy as np

cm = np.array([[1763, 0],
               [0, 237]])

# Normalize by total
total = cm.sum()
values = (cm.flatten() / total) * 100  # convert to %
labels = [
    "True Benign → Pred. Benign",
    "True Benign → Pred. DDoS",
    "True DDoS → Pred. Benign",
    "True DDoS → Pred. DDoS"
]

plt.figure(figsize=(8, 5))
plt.bar(labels, values, color=['#4CAF50', '#F44336', '#F44336', '#4CAF50'])

for i, v in enumerate(values):
    plt.text(i, v + 0.01, f"{v:.3f}%", ha='center', fontweight='bold')

plt.xticks(rotation=25, ha='right')
plt.ylabel("Percentage of Total Samples (%)")
plt.title("Confusion Matrix as Histogram (Percentages)")
plt.tight_layout()
plt.show()
