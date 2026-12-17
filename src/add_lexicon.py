import random
import re
import pandas as pd
from nltk.corpus import brown

random.seed(7)
BASE = "data/dakshina_dataset_v1.0"
LANGS = {"te": "Telugu", "kn": "Kannada", "ta": "Tamil", "ml": "Malayalam"}

def clean(text):
    text = re.sub(r"[^a-z\s]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()

def phrases(words, label, n_single=12000, n_phrase=6000):
    rows = [(w, label) for w in words[:n_single]]
    for _ in range(n_phrase):
        rows.append((" ".join(random.sample(words, random.randint(2, 3))), label))
    return rows

rows = []
for code, name in LANGS.items():
    path = f"{BASE}/{code}/lexicons/{code}.translit.sampled.train.tsv"
    words = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2:
                w = clean(parts[1])
                if w and " " not in w:
                    words.append(w)
    words = list(dict.fromkeys(words))
    random.shuffle(words)
    print(name, "unique romanized words:", len(words))
    rows += phrases(words, name)

eng = sorted({w.lower() for w in brown.words() if w.isalpha() and len(w) > 1})
random.shuffle(eng)
print("English unique words:", len(eng))
rows += phrases(eng, "English")

old = pd.read_csv("data/train.csv")
extra = pd.DataFrame(rows, columns=["text", "label"])
new = pd.concat([old, extra]).dropna().drop_duplicates()
new.to_csv("data/train_plus.csv", index=False)
print("\nOld training size:", len(old))
print("New training size:", len(new))
print(new.label.value_counts())