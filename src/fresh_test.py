import time
from collections import Counter
from pipeline import process_text
from romanized_ml import predict_romanized

# DELETE these examples and write your own: (text, language)
TESTS = [
    ("nuvvu em chestunnav ee time lo ekada", "Telugu"),
    ("repu kaludhama", "Telugu"),
    ("naku nenu chudaniki kuda chala kastam ga undhi ani anukuntuna", "Telugu"),
    ("repu nenu sayantharam ki nenu intilo undali", "Telugu"),
    ("get well soon", "English"),
    ("ok bro wait for a sec", "English"),
    ("where are you now i am waiting for you", "English"),
    ("How are you?", "English"),
    ("I'm good!", "English"),
    ("What are you doing?", "English"),
    ("Wait a minute.", "English"),
    ("I'm going to college.", "English"),
    ("Today's class was really boring.", "English"),
    ("Have you eaten? If not, let's eat together.", "English"),
    ("See you tomorrow, I'm a little busy today.", "English"),

    ("Ela unnav?", "Telugu"),
    ("Bagunnanu!", "Telugu"),
    ("Em chestunnav?", "Telugu"),
    ("Konchem aagu.", "Telugu"),
    ("Nenu college ki velthunnanu.", "Telugu"),
    ("Ee roju class chala boring ga undi.", "Telugu"),
    ("Tinnava? Ledu ante kalisi veldham.", "Telugu"),
    ("Repu kaluddam, ivala konchem busy ga unna.", "Telugu"),

    ("Hegiddiya?", "Kannada"),
    ("Chennagide!", "Kannada"),
    ("En madthiya?", "Kannada"),
    ("Swalpa wait maadu.", "Kannada"),
    ("Naanu college ge hogtha idini.", "Kannada"),
    ("Ivattu class tumba boring aagittu.", "Kannada"),
    ("Oota aaytha? Illa andre jothege oota madona.", "Kannada"),
    ("Nale sigona, ivattu swalpa busy idini.", "Kannada"),

    ("Eppadi irukka?", "Tamil"),
    ("Nalla irukken!", "Tamil"),
    ("Enna panra?", "Tamil"),
    ("Konjam iru.", "Tamil"),
    ("Naan college ku poren.", "Tamil"),
    ("Innaiku class romba boring ah irundhuchu.", "Tamil"),
    ("Saaptiya? Illana serndhu saapdalam.", "Tamil"),
    ("Naalaikku paakalam, inniku konjam busy ah irukken.", "Tamil"),

    ("Sugham aano?", "Malayalam"),
    ("Nannayittundu!", "Malayalam"),
    ("Entha cheyyunne?", "Malayalam"),
    ("Kurachu nilkku.", "Malayalam"),
    ("Njan college-il pokukayaanu.", "Malayalam"),
    ("Innu class valare boring aayirunnu.", "Malayalam"),
    ("Food kazhicho? Illenkil namukku orumichu kazhikkam.", "Malayalam"),
    ("Naale kaanam, innu njan kurachu busy aanu.", "Malayalam"),
]

ml_ok = ml_n = conf_ok = conf_n = pipe_ok = 0
methods = Counter()

for text, lang in TESTS:
    expected = "English" if lang == "English" else "Romanized " + lang
    ml_lang, conf = predict_romanized(text)
    r = process_text(text)
    pipe_ok += r["language"] == expected
    ml_n += 1
    ml_ok += ml_lang == lang
    if conf >= 0.85:
        conf_n += 1
        conf_ok += ml_lang == lang
    methods[r["method"]] += 1
    flag = "OK   " if r["language"] == expected else "WRONG"
    print(f"{flag} | {text} | expected {lang} | model: {ml_lang} {conf:.0%} | final: {r['language']} by {r['method']}")
    time.sleep(4)

n = len(TESTS)
print(f"\nTrained model alone:        {ml_ok}/{n}")
print(f"Model when >=85% confident: {conf_ok}/{conf_n} (covers {conf_n}/{n})")
print(f"Full pipeline:              {pipe_ok}/{n}")
print("Decided by:", dict(methods))