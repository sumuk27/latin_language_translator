import unicodedata
import pytesseract
from PIL import Image, ImageOps
import re
from script_detect import detect_scripts, char_script

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

LANGS = "eng+tel+kan+tam+mal"
SCRIPT_TO_LANG = {"Telugu": "tel", "Kannada": "kan", "Tamil": "tam", "Malayalam": "mal"}

def preprocess(img):
    img = img.convert("L")
    w, h = img.size
    if w < 1800:
        scale = 1800 / w
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    return ImageOps.autocontrast(img)

def clean_lines(text):
    kept = []
    for line in text.splitlines():
        s = line.strip()
        if s:
            has_native = any(char_script(c) not in (None, "Latin") for c in s)
            alnum = sum(c.isalnum() for c in s)
            letters = sum(c.isalpha() for c in s)
            has_digit = any(c.isdigit() for c in s)
            core = [c for c in s if c.isalpha() or unicodedata.category(c).startswith("M")]
            if not has_native and alnum < 6:
                continue
            if not has_native and any(c in "$><|_~^{}[]\\" for c in s):
                continue
            if has_native and letters <= 2 and has_digit:
                continue
            if has_native and len(core) <= 2:
                continue
            if s.count("_") >= 2:
                continue
        kept.append(s)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()

def image_to_text(path):
    img = preprocess(Image.open(path))
    first = pytesseract.image_to_string(img, lang=LANGS)
    scripts = detect_scripts(first)
    native = {k: v for k, v in scripts.items() if k != "Latin"}
    if native:
        dominant = max(native, key=native.get)
        text = pytesseract.image_to_string(img, lang=SCRIPT_TO_LANG[dominant] + "+eng")
        return clean_lines(text)
    return first

if __name__ == "__main__":
    import sys
    print(image_to_text(sys.argv[1]))