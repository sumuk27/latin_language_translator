RANGES = {
    "Tamil":     (0x0B80, 0x0BFF),
    "Telugu":    (0x0C00, 0x0C7F),
    "Kannada":   (0x0C80, 0x0CFF),
    "Malayalam": (0x0D00, 0x0D7F),
}

def char_script(ch):
    cp = ord(ch)
    for name, (lo, hi) in RANGES.items():
        if lo <= cp <= hi:
            return name
    if ch.isascii() and ch.isalpha():
        return "Latin"
    return None

def detect_scripts(text):
    counts = {}
    for ch in text:
        s = char_script(ch)
        if s:
            counts[s] = counts.get(s, 0) + 1
    total = sum(counts.values())
    if total == 0:
        return {}
    return {k: round(v / total, 2) for k, v in counts.items()}

if __name__ == "__main__":
    tests = [
        "నేను బజార్ కి వెళ్తున్నాను",
        "ನಾನು ಮಾರುಕಟ್ಟೆಗೆ ಹೋಗುತ್ತಿದ್ದೇನೆ",
        "நான் சந்தைக்கு போகிறேன்",
        "ഞാൻ ചന്തയിലേക്ക് പോകുന്നു",
        "naanu bazaar ki veltunna",
        "నేను office కి వెళ్తున్నా",
    ]
    for t in tests:
        print(t, "->", detect_scripts(t))