import os
import re
import joblib

_model = None

def _load():
    global _model
    if _model is None:
        path = os.path.join(os.path.dirname(__file__), "..", "models", "romanized_model2.joblib")
        _model = joblib.load(path)
    return _model

def predict_romanized(text):
    t = re.sub(r"\s+", " ", re.sub(r"[^a-z\s]", " ", text.lower())).strip()
    if not t:
        return None, 0.0
    m = _load()
    probs = m.predict_proba([t])[0]
    i = probs.argmax()
    return m.classes_[i], float(probs[i])

if __name__ == "__main__":
    for s in ["naanu bazaar ki veltunna", "yenu madtidiya", "see you tomorrow", "saptiya"]:
        print(s, "->", predict_romanized(s))