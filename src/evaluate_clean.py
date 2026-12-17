import os
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from romanized import detect_romanized

os.makedirs("results", exist_ok=True)
train1 = pd.read_csv("data/train.csv").dropna()
train2 = pd.read_csv("data/train_plus.csv").dropna()
test = pd.read_csv("data/test.csv").dropna()

seen = set(train1.text) | set(train2.text)
before = len(test)
test = test[~test.text.isin(seen)].reset_index(drop=True)
print(f"Test examples: {before} -> {len(test)} (removed {before - len(test)} that also appear in training)\n")

m1 = joblib.load("models/romanized_model.joblib")
m2 = joblib.load("models/romanized_model2.joblib")

def wordlist_predict(t):
    lang, _ = detect_romanized(t)
    return lang if lang else "English"

preds = {
    "Word lists only": test.text.map(wordlist_predict),
    "Model 1": pd.Series(m1.predict(test.text)),
    "Model 2": pd.Series(m2.predict(test.text)),
}

short = test.text.str.split().str.len() <= 4
rows = []
for name, p in preds.items():
    rows.append({
        "System": name,
        "Overall": accuracy_score(test.label, p),
        "Short (1-4 words)": accuracy_score(test.label[short], p[short]),
        "Long (5+ words)": accuracy_score(test.label[~short], p[~short]),
    })
table = pd.DataFrame(rows).round(4)
print(table.to_string(index=False))
table.to_csv("results/accuracy_table.csv", index=False)

print("\nModel 2 per-language results:\n")
report = classification_report(test.label, preds["Model 2"], digits=3)
print(report)
open("results/model2_report.txt", "w").write(report)

labels = list(m2.classes_)
cm = confusion_matrix(test.label, preds["Model 2"], labels=labels)
fig, ax = plt.subplots(figsize=(6, 5))
ax.imshow(cm, cmap="Blues")
ax.set_xticks(range(len(labels)))
ax.set_xticklabels(labels, rotation=45, ha="right")
ax.set_yticks(range(len(labels)))
ax.set_yticklabels(labels)
for i in range(len(labels)):
    for j in range(len(labels)):
        ax.text(j, i, cm[i, j], ha="center", va="center",
                color="white" if cm[i, j] > cm.max() / 2 else "black")
ax.set_xlabel("Predicted")
ax.set_ylabel("Actual")
ax.set_title("Model 2: confusion matrix")
plt.tight_layout()
plt.savefig("results/confusion_matrix.png", dpi=200)

fig, ax = plt.subplots(figsize=(7, 4))
cols = ["Overall", "Short (1-4 words)", "Long (5+ words)"]
w = 0.25
for k, (name, row) in enumerate(table.set_index("System").iterrows()):
    ax.bar([i + k * w for i in range(3)], [row[c] * 100 for c in cols], w, label=name)
ax.set_xticks([i + w for i in range(3)])
ax.set_xticklabels(cols)
ax.set_ylabel("Accuracy (%)")
ax.set_ylim(0, 100)
ax.set_title("Romanized language detection: held-out test set")
ax.legend()
plt.tight_layout()
plt.savefig("results/accuracy_comparison.png", dpi=200)
print("\nSaved figures and tables in the results folder.")