import re
import joblib

m1 = joblib.load("models/romanized_model.joblib")
m2 = joblib.load("models/romanized_model2.joblib")

TESTS = [
    ("I am going to the market tomorrow", "English"),
    ("nenu repu market ki veltunnanu", "Telugu"),
    ("neenu naale market ge hogtini", "Kannada"),
    ("naan naalaikku santhaikku pogiren", "Tamil"),
    ("njan naale market il pokunnu", "Malayalam"),
    ("meeru ela unnaru", "Telugu"),
    ("evide pokunnu", "Malayalam"),
    ("bagunnava", "Telugu"),
    ("annam tinnava", "Telugu"),
    ("nuvvu ekkadiki velthunnav", "Telugu"),
    ("nanna ninna vacharu", "Telugu"),
    ("oota aaitha", "Kannada"),
    ("yenu madtidiya", "Kannada"),
    ("nanna jothe baa", "Kannada"),
    ("saptiya", "Tamil"),
    ("enga poringa", "Tamil"),
    ("ennaku pasikkuthu", "Tamil"),
    ("enikku vishakkunnu", "Malayalam"),
    ("enthaanu cheyyunnath", "Malayalam"),
    ("nee evideya", "Malayalam"),
    ("reach station soon", "English"),
    ("see you tomorrow", "English"),
    ("naku chala kastam ga undhi ani anipisthundhi", "Telugu"),
]

def clean(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z\s]", " ", t.lower())).strip()

def predict(model, text):
    probs = model.predict_proba([clean(text)])[0]
    i = probs.argmax()
    return model.classes_[i], probs[i]

c1 = c2 = 0
for text, expected in TESTS:
    g1, p1 = predict(m1, text)
    g2, p2 = predict(m2, text)
    c1 += g1 == expected
    c2 += g2 == expected
    print(f"{text}\n   expected {expected:9} | model1: {g1:9} {p1:4.0%} {'ok' if g1 == expected else 'WRONG'} | model2: {g2:9} {p2:4.0%} {'ok' if g2 == expected else 'WRONG'}")

print(f"\nModel 1: {c1}/{len(TESTS)}   Model 2: {c2}/{len(TESTS)}")