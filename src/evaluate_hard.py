import time
from pipeline import process_text

TESTS = [
    ("annam tinnava", "Romanized Telugu"),
    ("nuvvu ekkadiki velthunnav", "Romanized Telugu"),
    ("nanna ninna vacharu", "Romanized Telugu"),
    ("oota aaitha", "Romanized Kannada"),
    ("yenu madtidiya", "Romanized Kannada"),
    ("nanna jothe baa", "Romanized Kannada"),
    ("saptiya", "Romanized Tamil"),
    ("enga poringa", "Romanized Tamil"),
    ("ennaku pasikkuthu", "Romanized Tamil"),
    ("enikku vishakkunnu", "Romanized Malayalam"),
    ("enthaanu cheyyunnath", "Romanized Malayalam"),
    ("nee evideya", "Romanized Malayalam"),
    ("reach station soon", "English"),
    ("see you tomorrow", "English"),
]

correct = 0
for text, expected in TESTS:
    got = process_text(text)["language"]
    ok = got == expected
    correct += ok
    print("OK   " if ok else "WRONG", "|", text, "| expected:", expected, "| got:", got)
    time.sleep(3)

print(f"\nAccuracy: {correct}/{len(TESTS)} = {round(100 * correct / len(TESTS))}%")