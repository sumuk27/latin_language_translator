import re
import joblib

model = joblib.load("models/romanized_model.joblib")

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

correct = 0
for text, expected in TESTS:
    probs = model.predict_proba([clean(text)])[0]
    best = probs.argmax()
    got = model.classes_[best]
    ok = got == expected
    correct += ok
    print("OK   " if ok else "WRONG", f"| {text} | expected: {expected} | got: {got} ({probs[best]:.0%})")

print(f"\nAccuracy: {correct}/{len(TESTS)} = {round(100 * correct / len(TESTS))}%")