import re
from ocr import image_to_text
from script_detect import detect_scripts
from romanized import detect_romanized
from romanized_ml import predict_romanized
from chat import classify_latin

INDIAN = ("Telugu", "Kannada", "Tamil", "Malayalam")
CONFIDENT = 0.85

def guess_language(text, scripts):
    if not scripts:
        return "Unknown", "none"
    major = [k for k, v in scripts.items() if v >= 0.10]
    if len(major) > 1:
        return "Code-mixed: " + " + ".join(major), "script"
    dominant = max(scripts, key=scripts.get)
    if dominant != "Latin":
        return dominant, "script"

    # 1. our trained model, when it is confident
    ml_lang, ml_conf = predict_romanized(text)
    if ml_lang and ml_conf >= CONFIDENT:
        if ml_lang == "English":
            return "English", "trained model"
        return "Romanized " + ml_lang, "trained model"

    # 2. word lists, when clearly ahead
    wl_lang, scores = detect_romanized(text)
    ranked = sorted(scores.values(), reverse=True)
    if wl_lang and ranked[0] >= 2 and ranked[0] > ranked[1]:
        return "Romanized " + wl_lang, "word lists"

    # 3. Gemini
    guess = classify_latin(text)
    if guess in INDIAN:
        return "Romanized " + guess, "Gemini"

    # 4. best remaining guess
    if wl_lang:
        return "Romanized " + wl_lang, "word lists (weak)"
    if ml_lang in INDIAN:
        return "Romanized " + ml_lang, "trained model (weak)"
    return "English", "default"

def process_text(text):
    scripts = detect_scripts(text)
    language, method = guess_language(text, scripts)
    return {"text": text, "scripts": scripts, "language": language, "method": method}

def process_image(path):
    return process_text(image_to_text(path))