import matplotlib.pyplot as plt
import numpy as np

# Confusion matrix values
cm = np.array([[235213, 31],
               [41, 242715]])


# Labels
classes = ['Benign', 'DDoS']
correct = [cm[0, 0], cm[1, 1]]     # true positives (correct)
incorrect = [cm[0, 1], cm[1, 0]]   # misclassified

# Bar positions
x = np.arange(len(classes))
width = 0.35

# Plot bars
plt.figure(figsize=(7, 5))
plt.bar(x - width/2, correct, width, label='Correct Predictions', color='steelblue')
plt.bar(x + width/2, incorrect, width, label='Misclassifications', color='salmon')

# Add labels
plt.xticks(x, classes)
plt.ylabel("Number of Samples")
plt.title("Confusion Matrix as Histogram")
plt.legend()
plt.grid(axis='y', linestyle='--', alpha=0.7)

plt.tight_layout()
plt.show()
