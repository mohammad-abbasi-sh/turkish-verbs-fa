#!/usr/bin/env python3
"""turkish-verbs-fa — Turkish verb conjugation for Persian speakers.

Zero-dependency (Python stdlib only). Conjugates a hand-checked A1-B1 verb
list (129 verbs, Persian glosses) across simdiki zaman (-yor), genis zaman
(aorist), gecmis zaman (-di), -mis gecmisi, gelecek zaman (-ecek) and emir
(imperative), in positive and negative; checks a learner's Turkish sentence
for verb-form errors where deterministically decidable; drills with quizzes;
exports Anki cards.

Turkish is agglutinative and almost fully regular: the engine implements
vowel harmony (2-way e/a, 4-way i/i/u/u), the 13 aorist exceptions
(gelir, alir, bilir, ...), the four stem mutations (git->gid, et->ed,
tat->tad, gut->gud), the de-/ye- e->i narrowing before vowel-initial
suffixes (diyecek, yiyecek — with deyin as the imperative exception)
and the -di/-ti rule (FSTKCSH), so every form is
computed, never guessed.

Usage:
  turkish_verbs.py conjugate <verb> [--tense T] [--json]
  turkish_verbs.py check "<sentence>" [--json]
  turkish_verbs.py quiz [--level A1|A2|B1] [--n N] [--seed N] [--answers a,b,c]
  turkish_verbs.py anki [--level ...] [--tenses simdiki,past] [--out file.tsv]
  turkish_verbs.py list [--level ...] [--exception]
  turkish_verbs.py rules <verb>

Exit codes: 0 = ok / no findings · 1 = verb not in list / findings ·
2 = usage error.
"""
import json
import os
import random
import sys

PERSONS = ["Ben", "Sen", "O", "Biz", "Siz", "Onlar"]
PERSON_PRONOUNS = {
    "Ben": [0], "ben": [0],
    "Sen": [1], "sen": [1],
    "O": [2], "o": [2],
    "Biz": [3], "biz": [3],
    "Siz": [4], "siz": [4],
    "Onlar": [5], "onlar": [5],
}
TENSES = ["simdiki", "aorist", "past", "mis", "future", "imperative"]
TENSE_LABELS = {
    "simdiki": "Şimdiki zaman (حال استمراری)",
    "aorist": "Geniş zaman (حال ساده)",
    "past": "Geçmiş zaman -di (گذشته)",
    "mis": "-miş geçmişi (گذشته نقلی)",
    "future": "Gelecek zaman (آینده)",
    "imperative": "Emir (امری)",
}

VOWELS = "aeıioöuü"
BACK = set("aıou")
VOICELESS = set("f s ş h p ç t k".split())
# The 13 monosyllabic stems that take -Ir in the aorist instead of -Ar.
AORIST_IR = {
    "almak", "bilmek", "bulmak", "gelmek", "görmek", "kalmak", "olmak",
    "ölmek", "sanmak", "varmak", "vermek", "vurmak", "durmak",
}
# The two monosyllabic stems ending in -e narrow it to i before
# vowel-initial suffixes: de- -> diyecek / diyor / diyen, ye- ->
# yiyecek / yiyor / yiyen. The imperative plural is the one asymmetry:
# yemek narrows (yiyin, yiyiniz) but demek keeps e and only takes the
# y buffer (deyin, deyiniz) — Vikisözlük conjugation tables +
# turkishmasterclass.com/emir-istek. Negatives never narrow
# (demeyecek, yemeyecek, demeyin, yemeyin).
E_NARROW = {"demek", "yemek"}


def _data_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "..", "data", "verbs.json")


def load_verbs():
    with open(_data_path(), encoding="utf-8") as f:
        data = json.load(f)
    return {v["inf"]: v for v in data["verbs"]}, data.get("meta", {})


VERBS, META = load_verbs()


# ---------------------------------------------------------------- harmony helpers

def _last_vowel(s):
    for ch in reversed(s):
        if ch in VOWELS:
            return ch
    return "e"


def _two(v):
    """2-way harmony: back vowel -> a, front vowel -> e."""
    return "a" if v in BACK else "e"


def _four(v):
    """4-way harmony: a/ı -> ı, e/i -> i, o/u -> u, ö/ü -> ü."""
    return {"a": "ı", "ı": "ı", "e": "i", "i": "i",
            "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[v]


def _vowel_count(s):
    return sum(1 for ch in s if ch in VOWELS)


# ---------------------------------------------------------------- stem helpers

def _base_entry(v):
    """The entry whose stem actually conjugates (etmek for yardım etmek)."""
    return VERBS[v.get("base", v["inf"])]


def _prefix(v):
    """The part before the conjugated base: 'yardım ' / 'kayb' / ''."""
    base = v.get("base", v["inf"])
    if v["inf"] == base:
        return ""
    return v["inf"][:len(v["inf"]) - len(base)]


def _stem(inf):
    """Infinitive minus -mek/-mak."""
    return inf[:-3]


def _plain_stem(entry):
    return _stem(entry["inf"])


def _conj_stem(entry):
    """Stem before vowel-initial suffixes (git->gid, et->ed, ...)."""
    return entry.get("vowel_stem", _plain_stem(entry))


def _neg_stem(entry):
    """Negative stem: plain stem + -me/-ma (2-way harmony)."""
    s = _plain_stem(entry)
    return s + "m" + _two(_last_vowel(s))


def _attach(prefix, form):
    return prefix + form


# ---------------------------------------------------------------- third-person forms

def _yor_stem(s):
    """Stem + -yor: the vowel before -yor is the 4-way form of the last
    vowel of the stem *without* its final vowel (söyle- -> söylüyor,
    başla- -> başlıyor, oku- -> okuyor; de- -> diyor, ye- -> yiyor).
    The same rule makes negatives right: okuma- -> okumuyor (u from oku-),
    başlama- -> başlamıyor (ı from başla-)."""
    if s[-1] in VOWELS:
        rest = s[:-1]
        lv = _last_vowel(rest) if _vowel_count(rest) else s[-1]
        return rest + _four(lv) + "yor"
    return s + _four(_last_vowel(s)) + "yor"


def _aorist3(entry):
    s = _conj_stem(entry)
    if s[-1] in VOWELS:
        return s + "r"
    if _vowel_count(s) == 1:
        if entry["inf"] in AORIST_IR:
            return s + _four(_last_vowel(s)) + "r"
        return s + _two(_last_vowel(s)) + "r"
    return s + _four(_last_vowel(s)) + "r"


def _past3(entry, neg=False):
    s = _neg_stem(entry) if neg else _plain_stem(entry)
    t = "t" if s[-1] in VOICELESS else "d"
    return s + t + _four(_last_vowel(s))


def _mis3(entry, neg=False):
    s = _neg_stem(entry) if neg else _plain_stem(entry)
    return s + "m" + _four(_last_vowel(s)) + "ş"


def _future3(entry, neg=False):
    s = _neg_stem(entry) if neg else _conj_stem(entry)
    lv = _last_vowel(s)
    if s[-1] in VOWELS:
        if not neg and entry["inf"] in E_NARROW:
            # de-/ye- narrow e -> i: diyecek, yiyecek (not *deyecek/*yeyecek).
            s = s[:-1] + "i"
        s = s + "y"
    return s + ("ecek" if lv in "eiöü" else "acak")


def _simdiki3(entry, neg=False):
    s = _neg_stem(entry) if neg else _conj_stem(entry)
    return _yor_stem(s)


def _tense3(entry, tense, neg=False):
    if tense == "simdiki":
        return _simdiki3(entry, neg)
    if tense == "aorist":
        if neg:
            s = _plain_stem(entry)
            return s + "m" + _two(_last_vowel(s)) + "z"
        return _aorist3(entry)
    if tense == "past":
        return _past3(entry, neg)
    if tense == "mis":
        return _mis3(entry, neg)
    if tense == "future":
        return _future3(entry, neg)
    raise ValueError("unknown tense: %s" % tense)


# ---------------------------------------------------------------- persons

def _persons(stem3, kind):
    """Six person forms of a 3rd-person stem.

    kind: 'standard' (simdiki/aorist: -Im, -sIn, -, -Iz, -sInIz, -lAr),
    'pastlike' (past/-miş: -m, -n, -, -k, -nIz, -lAr),
    'future' (k -> ğ before vowel-initial 1sg/1pl suffixes).
    """
    lv = _last_vowel(stem3)
    I = _four(lv)
    A = _two(lv)
    if kind == "standard":
        return [stem3 + I + "m", stem3 + "s" + I + "n", stem3,
                stem3 + I + "z", stem3 + "s" + I + "n" + I + "z",
                stem3 + "l" + A + "r"]
    if kind == "pastlike":
        return [stem3 + "m", stem3 + "n", stem3,
                stem3 + "k", stem3 + "n" + I + "z",
                stem3 + "l" + A + "r"]
    if kind == "future":
        return [stem3[:-1] + "ğ" + I + "m", stem3 + "s" + I + "n", stem3,
                stem3[:-1] + "ğ" + I + "z",
                stem3 + "s" + I + "n" + I + "z",
                stem3 + "l" + A + "r"]
    raise ValueError("unknown kind: %s" % kind)


def _neg_aorist_persons(entry):
    """Negative aorist: gelmem / gelmezsin / gelmez / gelmeyiz /
    gelmezsiniz / gelmezler — 1sg and 1pl keep -me, the rest use -mez.
    Person-suffix vowels harmonize with the -me/-mez vowel, not the stem."""
    s = _plain_stem(entry)
    lv = _last_vowel(s)
    I = _four(_two(lv))
    A = _two(lv)
    me = "m" + _two(lv)
    mez = "m" + _two(lv) + "z"
    return [s + me + "m", s + mez + "s" + I + "n", s + mez,
            s + me + "y" + I + "z",
            s + mez + "s" + I + "n" + I + "z",
            s + mez + "l" + A + "r"]


def _imperative(entry, neg=False):
    """(sen, siz, resmi-siz): gel / gelin / geliniz."""
    if neg:
        s = _neg_stem(entry)
        lv = _last_vowel(s)
        I = _four(lv)
        return (s, s + "y" + I + "n", s + "y" + I + "n" + I + "z")
    s = _plain_stem(entry)
    c = _conj_stem(entry)
    lv = _last_vowel(c)
    I = _four(lv)
    if entry["inf"] == "yemek":
        # ye- narrows in the imperative plural (yiyin, yiyiniz);
        # de- alone keeps e and only takes the y buffer (deyin, deyiniz).
        c = c[:-1] + "i"
    pl = c + ("y" if c[-1] in VOWELS else "") + I + "n"
    formal = c + ("y" if c[-1] in VOWELS else "") + I + "n" + I + "z"
    return (s, pl, formal)


def _conjugate_base(entry, tense, neg=False):
    """Six forms (three for imperative) of the base entry, no prefix."""
    if tense == "imperative":
        return list(_imperative(entry, neg))
    stem3 = _tense3(entry, tense, neg)
    if tense == "aorist" and neg:
        return _neg_aorist_persons(entry)
    if tense in ("simdiki", "aorist", "mis"):
        return _persons(stem3, "standard")
    if tense == "past":
        return _persons(stem3, "pastlike")
    if tense == "future":
        return _persons(stem3, "future")
    raise ValueError("unknown tense: %s" % tense)


def conjugate(v, tense, neg=False):
    """All forms of a verb in a tense (compound prefix kept in place)."""
    if tense not in TENSES:
        raise ValueError("unknown tense: %s" % tense)
    entry = _base_entry(v)
    prefix = _prefix(v)
    return [_attach(prefix, f) for f in _conjugate_base(entry, tense, neg)]


def full_paradigm(v):
    out = {}
    for t in TENSES:
        out[t] = conjugate(v, t)
    out["negative"] = {t: conjugate(v, t, neg=True) for t in TENSES}
    return out


# ---------------------------------------------------------------- lookup

def lookup(inf):
    return VERBS.get(inf)


def suggest(inf):
    """Closest verbs by prefix/contains, for 'not in list' messages."""
    cands = [k for k in VERBS if k.startswith(inf[:3]) or inf[:3] in k]
    return sorted(cands)[:5]


# ---------------------------------------------------------------- check

def _build_form_index():
    """Map every known surface form -> list of (verb, tense, person, neg)."""
    idx = {}
    for inf, v in VERBS.items():
        for t in ("simdiki", "aorist", "past", "mis", "future"):
            for neg in (False, True):
                for i, f in enumerate(conjugate(v, t, neg)):
                    idx.setdefault(f, []).append((inf, t, i, neg))
        for neg in (False, True):
            for f in conjugate(v, "imperative", neg):
                idx.setdefault(f, []).append((inf, "imperative", None, neg))
    return idx


def _build_wrong_index():
    """Map plausible learner errors -> (verb, tense, person, correct form).

    (1) aorist -Ar for one of the 13 exceptions: *gelerim for gelirim;
    (2) unmutated stem before a vowel-initial suffix: *gitiyorum for
    gidiyorum, *gitecek for gidecek, *gitirim for giderim;
    (2b) missed e->i narrowing in the future: *yeyecek for yiyecek,
    *deyecek for diyecek (all six persons);
    (3) -di after a voiceless stem-final consonant, and -ti after a
    voiced one: *gitdim for gittim, *geltim for geldim.
    All six persons are generated for each error pattern.
    """
    idx = {}

    def put_all(wrong3, tense, kind, v):
        """Expand a wrong 3rd-person form into all six persons."""
        for i, wrong in enumerate(_persons(wrong3, kind)):
            if wrong not in idx:
                idx[wrong] = (v["inf"], tense, i, conjugate(v, tense)[i])

    for inf, v in VERBS.items():
        entry = _base_entry(v)
        prefix = _prefix(v)
        # (1) aorist exceptions with regular -Ar
        if entry["inf"] in AORIST_IR:
            s = _conj_stem(entry)
            wrong3 = prefix + s + _two(_last_vowel(s)) + "r"
            put_all(wrong3, "aorist", "standard", v)
        # (2) unmutated stem
        if entry.get("vowel_stem"):
            plain = _plain_stem(entry)
            lv = _last_vowel(plain)
            put_all(prefix + plain + _four(lv) + "yor",
                    "simdiki", "standard", v)
            put_all(prefix + plain + ("ecek" if lv in "eiöü" else "acak"),
                    "future", "future", v)
            put_all(prefix + plain + _four(lv) + "r",
                    "aorist", "standard", v)
        # (2b) missed e->i narrowing in the future: *yeyecek / *deyecek
        if entry["inf"] in E_NARROW:
            plain = _plain_stem(entry)
            lv = _last_vowel(plain)
            put_all(prefix + plain + "y" +
                    ("ecek" if lv in "eiöü" else "acak"),
                    "future", "future", v)
        # (3) -di/-ti confusion
        plain = _plain_stem(entry)
        lv = _last_vowel(plain)
        if plain[-1] in VOICELESS:
            wrong3 = prefix + plain + "d" + _four(lv)
        else:
            wrong3 = prefix + plain + "t" + _four(lv)
        put_all(wrong3, "past", "pastlike", v)
    return idx


FORM_INDEX = None
WRONG_INDEX = None


def form_index():
    global FORM_INDEX
    if FORM_INDEX is None:
        FORM_INDEX = _build_form_index()
    return FORM_INDEX


def wrong_index():
    global WRONG_INDEX
    if WRONG_INDEX is None:
        WRONG_INDEX = _build_wrong_index()
    return WRONG_INDEX


def check_sentence(sentence):
    """Check a simple Turkish sentence for verb-form errors.

    Handles: pronoun + finite form (verb last, SOV order — middle words
    are ignored, so 'Ben eve gidiyorum' is checked on 'gidiyorum');
    pronoun + wrong aorist/mutation/-di form from the error index.
    Only flags what is decidable. Returns a list of finding dicts
    (empty = no findings).
    """
    toks = sentence.strip().split()
    if len(toks) < 2:
        return [{"error": "usage",
                 "message": "جمله باید دست‌کم ضمیر + فعل داشته باشد، مثل: Ben geliyorum"}]
    pron = toks[0]
    if pron not in PERSON_PRONOUNS:
        return [{"error": "usage",
                 "message": "جمله باید با ضمیر شروع شود (Ben, Sen, O, Biz, Siz, Onlar)"}]
    person = PERSON_PRONOUNS[pron][0]
    form = toks[-1].strip(".!?")
    idx = form_index()

    hits = idx.get(form, [])
    if hits:
        # Imperative only fits Sen/Siz.
        imp = [h for h in hits if h[1] == "imperative"]
        finite = [h for h in hits if h[1] != "imperative"]
        if imp and person in (1, 4):
            return []
        if finite:
            same = [h for h in finite if h[2] == person]
            if same:
                return []
            inf, tense, _, neg = finite[0]
            v = lookup(inf)
            want = conjugate(v, tense, neg)[person]
            return [{"error": "form",
                     "got": sentence,
                     "want": toks[0] + " " + want,
                     "message": "«%s» صورت «%s» برای «%s» است؛ برای «%s» باید «%s» باشد."
                                % (form, PERSONS[finite[0][2]], v["inf"],
                                   PERSONS[person], want)}]
        if imp:
            return [{"error": "form",
                     "got": sentence,
                     "message": "صورت امری («%s») فقط با «Sen» یا «Siz» می‌آید، نه با «%s»."
                                % (form, PERSONS[person])}]
    wrong = wrong_index().get(form)
    if wrong:
        inf, tense, person_want, want = wrong
        v = lookup(inf)
        if tense == "aorist" and v and _base_entry(v)["inf"] in AORIST_IR:
            why = ("«%s» از ۱۳ فعل استثنای geniş zaman است: صورت درست «%s» است، نه «%s»."
                   % (inf, want, form))
        elif tense in ("simdiki", "future", "aorist"):
            why = ("ریشه «%s» قبل از پسوند واکه‌ای عوض می‌شود: صورت درست «%s» است، نه «%s»."
                   % (inf, want, form))
        else:  # past: -di/-ti confusion, direction depends on the stem
            entry = _base_entry(v)
            if _plain_stem(entry)[-1] in VOICELESS:
                why = ("«%s» به صامت بی‌صدا ختم می‌شود، پس گذشته‌اش با «-ti» ساخته "
                       "می‌شود: صورت درست «%s» است، نه «%s»." % (inf, want, form))
            else:
                why = ("«%s» به صامت صدادار ختم می‌شود، پس گذشته‌اش با «-di» ساخته "
                       "می‌شود: صورت درست «%s» است، نه «%s»." % (inf, want, form))
        return [{"error": "form",
                 "got": sentence,
                 "want": toks[0] + " " + want,
                 "message": why}]
    return []


# ---------------------------------------------------------------- quiz / anki

def quiz_questions(n, level=None, seed=None,
                   tenses=("simdiki", "aorist", "past")):
    rng = random.Random(seed)
    pool = [v for v in VERBS.values() if level is None or v["level"] == level]
    pool.sort(key=lambda v: v["inf"])
    out = []
    for _ in range(n):
        v = rng.choice(pool)
        tense = rng.choice(list(tenses))
        person = rng.randrange(6)
        want = conjugate(v, tense)[person]
        out.append({"verb": v["inf"], "fa": v["fa"], "tense": tense,
                    "person": person, "want": want})
    return out


def anki_rows(level=None, tenses=("simdiki", "past")):
    rows = []
    for inf in sorted(VERBS):
        v = VERBS[inf]
        if level is not None and v["level"] != level:
            continue
        for tense in tenses:
            forms = conjugate(v, tense)
            for i, f in enumerate(forms):
                front = "%s (%s) — %s, %s" % (inf, v["fa"],
                                              TENSE_LABELS[tense], PERSONS[i])
                back = "%s — %s" % (f, v["fa"])
                rows.append((front, back))
    return rows


# ---------------------------------------------------------------- rules

def rules_text(v):
    lines = []
    lines.append("%s — %s" % (v["inf"], v["fa"]))
    lines.append("سطح %s" % v["level"])
    entry = _base_entry(v)
    if v.get("base"):
        lines.append("فعل ترکیبی: «%s» + «%s» — صرف فقط روی «%s» انجام می‌شود "
                     "و «%s» سر جایش می‌ماند (yardım ediyorum)."
                     % (_prefix(v).strip(), v["base"], v["base"],
                        _prefix(v).strip()))
    stem = _plain_stem(entry)
    if entry.get("vowel_stem"):
        lines.append("تغییر ریشه: «%s» قبل از پسوندهایی که با واکه شروع می‌شوند "
                     "به «%s» تبدیل می‌شود: %s، %s، %s — ولی قبل از -di که با "
                     "صامت شروع می‌شود همان «%s» می‌ماند: %s."
                     % (stem, entry["vowel_stem"],
                        conjugate(v, "simdiki")[2], conjugate(v, "future")[2],
                        conjugate(v, "aorist")[2], stem,
                        conjugate(v, "past")[2]))
    if entry["inf"] in E_NARROW:
        if entry["inf"] == "yemek":
            lines.append("تغییر واکهٔ ریشه: «ye-» قبل از پسوند واکه‌ای «e» به "
                         "«i» تبدیل می‌شود: yiyecek، yiyor — و در امری جمع هم: "
                         "yiyin، yiyiniz.")
        else:
            lines.append("تغییر واکهٔ ریشه: «de-» قبل از پسوند واکه‌ای «e» به "
                         "«i» تبدیل می‌شود: diyecek، diyor — ولی در امری جمع "
                         "همان «de» می‌ماند: deyin، deyiniz.")
    # aorist type
    if stem[-1] in VOWELS:
        lines.append("Geniş zaman: چون ریشه به واکه ختم می‌شود، فقط «-r» می‌گیرد: "
                     "%s." % conjugate(v, "aorist")[2])
    elif entry["inf"] in AORIST_IR:
        lines.append("Geniş zaman: «%s» از ۱۳ فعل استثناست — با این‌که تک‌هجایی "
                     "است، «-%s» می‌گیرد نه «-%s»: %s."
                     % (v["inf"], _four(_last_vowel(stem)) + "r",
                        _two(_last_vowel(stem)) + "r",
                        conjugate(v, "aorist")[2]))
    elif _vowel_count(stem) == 1:
        lines.append("Geniş zaman: ریشه تک‌هجایی است، پس «-%s» می‌گیرد: %s."
                     % (_two(_last_vowel(stem)) + "r",
                        conjugate(v, "aorist")[2]))
    else:
        lines.append("Geniş zaman: ریشه چند‌هجایی است، پس «-%s» می‌گیرد: %s."
                     % (_four(_last_vowel(stem)) + "r",
                        conjugate(v, "aorist")[2]))
    if stem[-1] in VOICELESS:
        lines.append("گذشته -di: چون ریشه به صامت بی‌صدا («%s») ختم می‌شود، "
                     "پسوند «-ti» می‌آید: %s." % (stem[-1], conjugate(v, "past")[2]))
    lines.append("منفی: حال استمراری %s، geniş زمان %s، گذشته %s، آینده %s."
                 % (conjugate(v, "simdiki", neg=True)[2],
                    conjugate(v, "aorist", neg=True)[2],
                    conjugate(v, "past", neg=True)[2],
                    conjugate(v, "future", neg=True)[2]))
    lines.append("امری: %s! / %s! / %s!"
                 % tuple(conjugate(v, "imperative")))
    lines.append("منفی امری: %s! — با «lütfen» مؤدبانه‌تر می‌شود."
                 % conjugate(v, "imperative", neg=True)[0])
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI

def _print_paradigm(v, tense=None, as_json=False):
    if as_json:
        data = {"verb": v["inf"], "fa": v["fa"], "level": v["level"]}
        if tense:
            data["tense"] = tense
            data["forms"] = dict(zip(PERSONS, conjugate(v, tense)))
            data["negative"] = dict(zip(PERSONS,
                                        conjugate(v, tense, neg=True)))
        else:
            data["paradigm"] = {t: dict(zip(PERSONS, conjugate(v, t)))
                                for t in TENSES if t != "imperative"}
            data["paradigm"]["imperative"] = {
                "sen": conjugate(v, "imperative")[0],
                "siz": conjugate(v, "imperative")[1],
                "resmi": conjugate(v, "imperative")[2]}
            data["negative"] = {
                t: (dict(zip(PERSONS, conjugate(v, t, neg=True)))
                    if t != "imperative" else
                    {"sen": conjugate(v, "imperative", neg=True)[0],
                     "siz": conjugate(v, "imperative", neg=True)[1],
                     "resmi": conjugate(v, "imperative", neg=True)[2]})
                for t in TENSES}
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    print("%s — %s  (سطح %s)" % (v["inf"], v["fa"], v["level"]))
    tenses = [tense] if tense else TENSES
    for t in tenses:
        forms = conjugate(v, t)
        neg = conjugate(v, t, neg=True)
        if t == "imperative":
            print("  %-28s sen: %s · siz: %s · resmi: %s"
                  % (TENSE_LABELS[t], forms[0], forms[1], forms[2]))
            print("  %-28s sen: %s · siz: %s · resmi: %s  (منفی)"
                  % ("", neg[0], neg[1], neg[2]))
        else:
            print("  %-28s %s" % (TENSE_LABELS[t],
                                   " | ".join("%s %s" % (p, f)
                                              for p, f in zip(PERSONS, forms))))
            print("  %-28s %s  (منفی)" % ("",
                                           " | ".join("%s %s" % (p, f)
                                                      for p, f in zip(PERSONS, neg))))


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    cmd = argv[0]
    args = argv[1:]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]

    if cmd == "conjugate":
        if not args:
            print("usage: conjugate <verb> [--tense T] [--json]", file=sys.stderr)
            return 2
        tense = None
        rest = []
        i = 0
        while i < len(args):
            if args[i] == "--tense" and i + 1 < len(args):
                tense = args[i + 1]
                i += 2
            else:
                rest.append(args[i])
                i += 1
        if not rest:
            print("usage: conjugate <verb> [--tense T] [--json]", file=sys.stderr)
            return 2
        v = lookup(rest[0])
        if v is None:
            print("«%s» در فهرست ۱۲۹ فعل نیست." % rest[0], file=sys.stderr)
            sug = suggest(rest[0])
            if sug:
                print("شاید منظورتان این‌هاست: %s" % ", ".join(sug), file=sys.stderr)
            return 1
        if tense and tense not in TENSES:
            print("tense باید یکی از این‌ها باشد: %s" % ", ".join(TENSES),
                  file=sys.stderr)
            return 2
        _print_paradigm(v, tense, as_json)
        return 0

    if cmd == "check":
        if not args:
            print('usage: check "<sentence>" [--json]', file=sys.stderr)
            return 2
        findings = check_sentence(" ".join(args))
        if as_json:
            print(json.dumps({"sentence": " ".join(args),
                              "findings": findings},
                             ensure_ascii=False, indent=2))
        else:
            if not findings:
                print("✓ مشکلی پیدا نشد (یا جمله قابل تصمیم‌گیری قطعی نبود).")
            for f in findings:
                print("✗ %s" % f.get("message", ""))
                if "want" in f:
                    print("  درستش: %s" % f["want"])
        return 1 if findings else 0

    if cmd == "list":
        level = None
        exception = False
        i = 0
        while i < len(args):
            if args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--exception":
                exception = True
                i += 1
            else:
                i += 1
        rows = [v for v in sorted(VERBS.values(), key=lambda x: x["inf"])
                if (level is None or v["level"] == level)
                and (not exception
                     or _base_entry(v)["inf"] in AORIST_IR)]
        for v in rows:
            tag = "استثنای aorist" if _base_entry(v)["inf"] in AORIST_IR else ""
            print("%-18s %-8s %-40s %s" % (v["inf"], v["level"], v["fa"], tag))
        print("%d فعل" % len(rows))
        return 0

    if cmd == "rules":
        if not args:
            print("usage: rules <verb>", file=sys.stderr)
            return 2
        v = lookup(args[0])
        if v is None:
            print("«%s» در فهرست نیست." % args[0], file=sys.stderr)
            return 1
        print(rules_text(v))
        return 0

    if cmd == "quiz":
        n, level, seed, answers = 5, None, None, None
        i = 0
        while i < len(args):
            if args[i] == "--n" and i + 1 < len(args):
                n = int(args[i + 1])
                i += 2
            elif args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--seed" and i + 1 < len(args):
                seed = int(args[i + 1])
                i += 2
            elif args[i] == "--answers" and i + 1 < len(args):
                answers = args[i + 1].split(",")
                i += 2
            else:
                i += 1
        qs = quiz_questions(n, level, seed)
        score = 0
        for k, q in enumerate(qs):
            print("سؤال %d: %s (%s) — %s، %s؟"
                  % (k + 1, q["verb"], q["fa"], TENSE_LABELS[q["tense"]],
                     PERSONS[q["person"]]))
            if answers is not None:
                ans = answers[k].strip() if k < len(answers) else ""
                print("  پاسخ شما: %s" % ans)
            else:
                ans = input("  پاسخ: ").strip()
            if ans == q["want"]:
                print("  ✓ درست!")
                score += 1
            else:
                print("  ✗ درستش: %s" % q["want"])
        print("نتیجه: %d از %d" % (score, len(qs)))
        return 0 if score == len(qs) else 1

    if cmd == "anki":
        level, out, tenses = None, None, ("simdiki", "past")
        i = 0
        while i < len(args):
            if args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--out" and i + 1 < len(args):
                out = args[i + 1]
                i += 2
            elif args[i] == "--tenses" and i + 1 < len(args):
                tenses = tuple(args[i + 1].split(","))
                i += 2
            else:
                i += 1
        rows = anki_rows(level, tenses)
        text = "\n".join("%s\t%s" % r for r in rows) + "\n"
        if out:
            with open(out, "w", encoding="utf-8") as f:
                f.write(text)
            print("%d کارت در %s نوشته شد." % (len(rows), out))
        else:
            sys.stdout.write(text)
        return 0

    print("دستور ناشناخته: %s" % cmd, file=sys.stderr)
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
