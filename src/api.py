import re
from flask import Flask, request, jsonify
from PIL import Image
from pipeline import process_text
from ocr import image_to_text
from chat import ask_ai, translate, to_native_script

app = Flask(__name__, static_folder="../frontend", static_url_path="")

@app.get("/")
def home():
    return app.send_static_file("index.html")
@app.after_request
def no_cache(resp):
    resp.headers["Cache-Control"] = "no-store"
    return resp

@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})

@app.post("/api/analyze")
def analyze():
    data = request.get_json()
    text = data.get("text", "")
    result = process_text(text)
    if result["language"].startswith("Romanized "):
        lang = result["language"].replace("Romanized ", "")
        result["native"] = to_native_script(result["text"], lang)
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if len(lines) > 1:
        result["lines"] = []
        for l in lines[:10]:
            r = process_text(l)
            result["lines"].append({"text": l, "language": r["language"], "method": r["method"]})
    return jsonify(result)

@app.post("/api/ocr")
def ocr():
    file = request.files["image"]
    Image.open(file.stream).save("temp_upload.png")
    text = image_to_text("temp_upload.png")
    return jsonify(process_text(text))

@app.post("/api/translate")
def translate_route():
    data = request.get_json()
    return jsonify({"translation": translate(data["text"], data["target"], data.get("source", ""))})

LANG_WORDS = ["English", "Telugu", "Kannada", "Tamil", "Malayalam"]

@app.post("/api/chat")
def chat_route():
    data = request.get_json()
    question = data["question"]
    context = data.get("context", "")
    history = data.get("history") or []
    q = question.lower()
    mentioned = [n for n in LANG_WORDS if n.lower() in q]
    if mentioned and re.search(r"\b(translate|say|write|convert)\b", q) \
            and re.search(r"\b(that|it|above)\b", q):
        target = max(mentioned, key=lambda n: q.rfind(n.lower()))
        last_ai = next((m["text"] for m in reversed(history) if m.get("role") == "ai"), "")
        source_text = last_ai or context.strip()
        if source_text:
            return jsonify({"answer": translate(source_text, target)})
    answer = ask_ai(question, context, data.get("reply_lang"), history)
    return jsonify({"answer": answer})
if __name__ == "__main__":
    app.run(port=5000, debug=True)