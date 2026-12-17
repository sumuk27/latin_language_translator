import re

WORDS = {
    "Telugu": {"naanu", "nenu", "meeru", "miru", "bagunnanu", "bagunnara", "ledu",
               "undi", "ekkada", "enti", "cheppu", "veltunna", "vellu", "kaadu",
               "avunu", "ippudu", "chala", "manchi", "vachanu", "telusu", "ayindi"},
    "Kannada": {"naanu", "neenu", "hegiddira", "chennagide", "illa", "ide", "yaake",
                "beku", "hogi", "barutthene", "gottu", "swalpa", "tumba", "saaku",
                "namma", "alli", "maadi"},
    "Tamil": {"naan", "nee", "eppadi", "irukkeenga", "irukken", "irukku", "enna",
              "illai", "vanakkam", "romba", "nalla", "vaanga", "theriyum", "venum",
              "aamam", "inga", "anga", "panna"},
    "Malayalam": {"njan", "ninakku", "sukhamano", "enthu", "entha", "alla", "ente",
                  "ningal", "vannu", "pokam", "venam", "ariyam", "sheri", "evide",
                  "ippo", "aanu", "kazhicho", "nee"},
}

def detect_romanized(text):
    words = re.findall(r"[a-z]+", text.lower())
    scores = {lang: sum(w in ws for w in words) for lang, ws in WORDS.items()}
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return None, scores
    return best, scores

if __name__ == "__main__":
    tests = [
        "naanu bazaar ki veltunna",
        "neenu hegiddira",
        "romba nalla irukku",
        "njan sukhamano",
        "I am going to the market",
    ]
    for t in tests:
        print(t, "->", detect_romanized(t))