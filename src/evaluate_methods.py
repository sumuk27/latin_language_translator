import time
from collections import Counter
from pipeline import process_text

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

methods = Counter()
correct = 0
for text, lang in TESTS:
    expected = "English" if lang == "English" else "Romanized " + lang
    r = process_text(text)
    ok = r["language"] == expected
    correct += ok
    methods[r["method"]] += 1
    print(f"{'OK   ' if ok else 'WRONG'} | {text} | got: {r['language']} | by: {r['method']}")
    time.sleep(2)

print(f"\nAccuracy: {correct}/{len(TESTS)}")
print("\nHow each sentence was decided:")
for m, n in methods.most_common():
    print(f"  {m}: {n}")