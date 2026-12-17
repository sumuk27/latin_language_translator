import unicodedata
import time
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from script_detect import detect_scripts, char_script

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"
def generate(**kwargs):
    for attempt in range(3):
        try:
            return client.models.generate_content(**kwargs)
        except Exception as e:
            s = str(e)
            if attempt < 2 and ("503" in s or "UNAVAILABLE" in s):
                time.sleep(2 * (attempt + 1))
                continue
            raise

EXPECTED_SCRIPT = {
    "English": "Latin",
    "Telugu": "Telugu",
    "Kannada": "Kannada",
    "Tamil": "Tamil",
    "Malayalam": "Malayalam",
}

def friendly_error(e):
    print("GEMINI ERROR:", repr(e))
    s = str(e)
    if "429" in s or "RESOURCE_EXHAUSTED" in s:
        return "Sorry, the free AI limit was reached. Please wait about a minute and try again."
    if "503" in s or "UNAVAILABLE" in s:
        return "Sorry, the AI service is busy right now. Please try again in a moment."
    return "Sorry, something went wrong. Please try again."

SYSTEM = (
    "You are a helpful assistant for Indian-language content. "
    "You understand Telugu, Kannada, Tamil, Malayalam and English, "
    "including Romanized and code-mixed text. "
    "When explaining what a sentence means, give only its literal meaning. "
    "Do not add interpretations, emotions or background that the sentence "
    "does not state. "
    "Reply in the language the user asks for. If none is asked, reply in the "
    "language the user writes in. Use one language per answer. "
    "When asked to translate or say something in a language, write it entirely "
    "in that language's own script, with no Romanized spelling and no English "
    "words in brackets. "
    "Write plain text only: no markdown, no asterisks, no bullet symbols. "
    "Spell words carefully and keep answers short."
)

def ask_ai(question, context="", reply_lang=None, history=None):
    prompt = question
    if context:
        prompt = f"Text from the user's input:\n{context}\n\nQuestion: {question}"
        q = question.lower()
    mentioned = [n for n in LANG_NAMES if n.lower() in q]
    if mentioned:
        target = max(mentioned, key=lambda n: q.rfind(n.lower()))
        prompt += f"\n\nReply in {LANG_NAMES[target]}."
    elif reply_lang and reply_lang != "Same as my message":
        prompt += f"\n\nReply in {LANG_NAMES.get(reply_lang, reply_lang)}."
    contents = []
    for m in (history or [])[-8:]:
        role = "user" if m.get("role") == "user" else "model"
        text = str(m.get("text", "")).strip()
        if text:
            contents.append(types.Content(role=role, parts=[types.Part(text=text)]))
    while contents and contents[0].role == "model":
        contents.pop(0)
    contents.append(types.Content(role="user", parts=[types.Part(text=prompt)]))
    try:
        response = generate(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=SYSTEM),
        )
        return response.text
    except Exception as e:
        return friendly_error(e)

LANG_NAMES = {
    "English": "English",
    "Telugu": "Telugu (తెలుగు, Telugu script)",
    "Kannada": "Kannada (ಕನ್ನಡ, Kannada script)",
    "Tamil": "Tamil (தமிழ், Tamil script)",
    "Malayalam": "Malayalam (മലയാളം, Malayalam script)",
}

def _translate_once(text, target, source="", extra=""):
    lang = LANG_NAMES.get(target, target)
    hint = f"The text is {source}. " if source else ""
    prompt = (
        f"Translate the following text into {lang}. {hint}"
        f"If the text is Romanized or code-mixed, understand it first, "
        f"then translate naturally.{extra}\n\n{text}"
    )
    try:
        response = generate(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0,
                system_instruction=(
                    "You are a translation engine. Output ONLY the translated "
                    "text in the requested language and script. No explanations, "
                    "no labels, no notes, no quotes."
                ),
            ),
        )
        return response.text.strip()
    except Exception as e:
        return friendly_error(e)

def classify_latin(text):
    try:
        response = generate(
            model=MODEL,
            contents=f"Text: {text}",
            config=types.GenerateContentConfig(
                temperature=0,
                system_instruction=(
                    "The text is written in English letters, but it may be a "
                    "Romanized Indian language, even if it is a single word. "
                    "Decide which language it is. Answer with exactly one word: "
                    "English, Telugu, Kannada, Tamil, Malayalam or Other."
                ),
            ),
        )
        return response.text.strip().strip(".")
    except Exception:
        return "Other"

def to_native_script(text, lang):
    expected = EXPECTED_SCRIPT.get(lang)
    for attempt in range(2):
        extra = "" if attempt == 0 else (
            f" Every letter must be written in the {lang} script. "
            f"Do not leave any English letters in the output."
        )
        try:
            response = generate(
                model=MODEL,
                contents=(
                    f"This {lang} text is written in English letters. Rewrite it in "
                    f"the native {lang} script. Do not translate it.{extra}\n\n{text}"
                ),
                config=types.GenerateContentConfig(
                    temperature=0,
                    system_instruction=(
                        "You are a transliteration engine. Output ONLY the text in the "
                        "native script. No explanations, no labels, no quotes."
                    ),
                ),
            )
        except Exception as e:
            print("GEMINI ERROR:", repr(e))
            return ""
        result = response.text.strip()
        print("TRANSLITERATE try", attempt + 1, lang, detect_scripts(result))
        if not expected or all(char_script(c) == expected for c in result if is_wordchar(c)):
            return result
    return ""

def is_wordchar(c):
    return unicodedata.category(c)[0] in ("L", "M")

def has_foreign(result, target):
    expected = EXPECTED_SCRIPT.get(target)
    for c in result:
        if not is_wordchar(c):
            continue
        s = char_script(c)
        if s == expected or s == "Latin":
            continue
        if unicodedata.name(c, "").startswith("LATIN"):
            continue
        return True
    return False

def translate(text, target, source=""):
    expected = EXPECTED_SCRIPT.get(target)

    def good(r):
        if r.startswith("Sorry,"):
            return True
        scripts = detect_scripts(r)
        if not scripts or not expected:
            return True
        script_ok = max(scripts, key=scripts.get) == expected
        latin_ok = target == "English" or scripts.get("Latin", 0) <= 0.05
        return script_ok and latin_ok and not has_foreign(r, target)

    result = _translate_once(text, target, source)
    print("TRANSLATE try 1:", target, detect_scripts(result))
    if good(result):
        return result

    if target != "English":
        english = _translate_once(text, "English", source)
        if not english.startswith("Sorry,"):
            result = _translate_once(english, target, "English")
            print("TRANSLATE try 2 (via English):", target, detect_scripts(result))
            if good(result):
                return result

    extra = (f" Write every word in the {target} script. "
             f"Do not leave any English letters or characters from other languages in the output.")
    result = _translate_once(text, target, source, extra)
    print("TRANSLATE try 3 (strict):", target, detect_scripts(result))
    if good(result):
        return result

    if result.startswith("Sorry,"):
        return result
    return f"Sorry, the translation did not come out in {target}. Please click Translate again."

if __name__ == "__main__":
    print(translate("naanu bazaar ki veltunna", "Tamil"))