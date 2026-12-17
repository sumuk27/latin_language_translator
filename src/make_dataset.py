import random
import re
import pandas as pd
from nltk.corpus import brown, nps_chat

random.seed(42)
BASE = "data/dakshina_dataset_v1.0"
LANGS = {"te": "Telugu", "kn": "Kannada", "ta": "Tamil", "ml": "Malayalam"}

def clean(text):
    text = re.sub(r"[^a-z\s]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()

def load_dakshina(code):
    sents = []
    path = f"{BASE}/{code}/romanized/{code}.romanized.rejoined.tsv"
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2:
                s = clean(parts[1])
                if s:
                    sents.append(s)
    return sents

def load_english():
    formal = [" ".join(s) for s in brown.sents()]
    random.shuffle(formal)
    chat = [" ".join(p) for p in nps_chat.posts()
            if not any("user" in w.lower() for w in p)]
    chat = [c for c in chat if c.upper() not in ("JOIN", "PART")]
    random.shuffle(chat)
    sents = [clean(s) for s in formal[:5000] + chat[:5000]]
    return [s for s in sents if s]

def make_samples(sents, label):
    out = []
    for s in sents:
        w = s.split()
        n = random.randint(1, 4)
        i = random.randint(0, max(0, len(w) - n))
        out.append((" ".join(w[i:i + n]), label))
        n = min(len(w), random.randint(5, 10))
        i = random.randint(0, max(0, len(w) - n))
        out.append((" ".join(w[i:i + n]), label))
    return out

data = {name: load_dakshina(code) for code, name in LANGS.items()}
data["English"] = load_english()

train, test = [], []
for label, sents in data.items():
    random.shuffle(sents)
    cut = int(len(sents) * 0.8)
    train += make_samples(sents[:cut], label)
    test += make_samples(sents[cut:], label)

for name, rows in (("train", train), ("test", test)):
    df = pd.DataFrame(rows, columns=["text", "label"]).drop_duplicates()
    df.to_csv(f"data/{name}.csv", index=False)
    print(name, len(df))
    print(df.label.value_counts())
    print()

print(df.sample(8, random_state=1).to_string())