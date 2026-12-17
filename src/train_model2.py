import os
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

train = pd.read_csv("data/train_plus.csv").dropna()
test = pd.read_csv("data/test.csv").dropna()

model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                    sublinear_tf=True, max_features=400000),
    LogisticRegression(max_iter=300, C=10),
)

print("Training on", len(train), "examples... this can take several minutes")
model.fit(train.text, train.label)

pred = model.predict(test.text)
print("\nOverall accuracy:", round(accuracy_score(test.label, pred), 4))

short = test.text.str.split().str.len() <= 4
print("Short texts (1-4 words):", round(accuracy_score(test.label[short], pred[short]), 4))
print("Long texts (5+ words):  ", round(accuracy_score(test.label[~short], pred[~short]), 4))

print("\n", classification_report(test.label, pred, digits=3))

labels = list(model.classes_)
cm = confusion_matrix(test.label, pred, labels=labels)
print(pd.DataFrame(cm, index=labels, columns=labels))

os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/romanized_model2.joblib")
print("\nModel saved to models/romanized_model2.joblib")