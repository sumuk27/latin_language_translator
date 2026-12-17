# Multilingual AI for Understanding Real-World Indian Language Content

An NLP project that understands Indian-language content written in different styles and formats: native script, Romanized text, code-mixed text, and text inside images.

**Languages:** Telugu, Kannada, Tamil, Malayalam, English

## Features

- Script detection (Telugu, Kannada, Tamil, Malayalam, Latin) using Unicode ranges
- Language detection, including Romanized text (for example, "naanu bazaar ki veltunna" is Romanized Telugu)
- Code-mixed text detection (for example, Telugu + English in one sentence)
- Transliteration of Romanized text into the native script
- OCR for images, posters and notices using Tesseract, with image clean-up and a two-pass read
- Translation between all five languages
- Chat assistant that answers in the user's preferred language
- Web interface built with HTML, CSS and JavaScript, with a Flask backend

## How it works

User input (text or image) -> OCR (images only) -> script detection -> language detection and Romanized handling -> translation / chat response -> output in the selected language

## Setup

1. Install Python 3.10 or newer.
2. Install Tesseract OCR for Windows (UB Mannheim build) with the English, Telugu, Kannada, Tamil and Malayalam language data. The code expects it at `C:\Program Files\Tesseract-OCR\tesseract.exe`.
3. Create a virtual environment and install the packages:

```
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

4. Get a free Gemini API key from Google AI Studio and create a file named `.env` in the project folder:

```
GEMINI_API_KEY=your_key_here
```

## Run

```
python src/api.py
```

Then open http://localhost:5000 in your browser.

An older Streamlit version of the interface is in `src/app.py` (needs `pip install streamlit`, then `streamlit run src/app.py`).

## Project structure

```
src/
  api.py            Flask backend
  ocr.py            Image to text (Tesseract, two-pass)
  script_detect.py  Script detection from Unicode ranges
  romanized.py      Romanized language detection (word lists)
  pipeline.py       Combines OCR, script and language detection
  chat.py           Gemini: chat, translation, transliteration
  evaluate.py       Easy test set (14 sentences)
  evaluate_hard.py  Harder test set (14 sentences)
frontend/
  index.html        Web interface
```

## Evaluation

Language detection on two small hand-written test sets:

- Easy set: 14/14
- Harder set: 13/14

These sets are small, so the numbers are indicative only.

## Known limitations

- OCR struggles with stylised fonts and low-quality images, and may add stray text.
- Very short or ambiguous Romanized text can be misclassified (for example, "nanna" means different things in Telugu and Kannada).
- Romanized detection uses small word lists plus an AI fallback, not a trained classifier.
- Chat, translation and transliteration need an internet connection and are subject to the free API limits.
- Text sent to the free Gemini tier may be used by Google to improve its models, so do not enter private information.

## Future work

- Train a Romanized-text classifier on a public dataset
- Add more Indian languages
- Offline translation models