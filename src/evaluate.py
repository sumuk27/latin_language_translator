from pipeline import process_text

TESTS = [
    ("నేను రేపు మార్కెట్‌కి వెళ్తున్నాను", "Telugu"),
    ("ನಾನು ನಾಳೆ ಮಾರುಕಟ್ಟೆಗೆ ಹೋಗುತ್ತಿದ್ದೇನೆ", "Kannada"),
    ("நான் நாளை சந்தைக்குப் போகிறேன்", "Tamil"),
    ("ഞാൻ നാളെ മാർക്കറ്റിൽ പോകുന്നു", "Malayalam"),
    ("I am going to the market tomorrow", "English"),
    ("nenu repu market ki veltunnanu", "Romanized Telugu"),
    ("neenu naale market ge hogtini", "Romanized Kannada"),
    ("naan naalaikku santhaikku pogiren", "Romanized Tamil"),
    ("njan naale market il pokunnu", "Romanized Malayalam"),
    ("meeru ela unnaru", "Romanized Telugu"),
    ("evide pokunnu", "Romanized Malayalam"),
    ("bagunnava", "Romanized Telugu"),
    ("నేను office కి వెళ్తున్నా", "Code-mixed: Telugu + Latin"),
    ("ನಾನು tomorrow ಬರ್ತೀನಿ", "Code-mixed: Kannada + Latin"),
]

correct = 0
for text, expected in TESTS:
    got = process_text(text)["language"]
    ok = got == expected
    correct += ok
    print("OK   " if ok else "WRONG", "|", text, "| expected:", expected, "| got:", got)

print(f"\nAccuracy: {correct}/{len(TESTS)} = {round(100 * correct / len(TESTS))}%")