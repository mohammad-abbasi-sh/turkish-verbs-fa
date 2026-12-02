#!/usr/bin/env python3
"""Tests for turkish-verbs-fa — run: python3 -m unittest discover -s tests -v"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, "skills", "turkish-verbs-fa", "scripts", "turkish_verbs.py")
DATA = os.path.join(ROOT, "skills", "turkish-verbs-fa", "data", "verbs.json")
sys.path.insert(0, os.path.join(ROOT, "skills", "turkish-verbs-fa", "scripts"))
import turkish_verbs as tv


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args],
                          capture_output=True, text=True)


def forms(inf, tense, neg=False):
    return tv.conjugate(tv.lookup(inf), tense, neg)


class TestHarmony(unittest.TestCase):
    def test_two_way(self):
        self.assertEqual(tv._two("a"), "a")
        self.assertEqual(tv._two("ı"), "a")
        self.assertEqual(tv._two("o"), "a")
        self.assertEqual(tv._two("u"), "a")
        self.assertEqual(tv._two("e"), "e")
        self.assertEqual(tv._two("i"), "e")
        self.assertEqual(tv._two("ö"), "e")
        self.assertEqual(tv._two("ü"), "e")

    def test_four_way(self):
        self.assertEqual(tv._four("a"), "ı")
        self.assertEqual(tv._four("ı"), "ı")
        self.assertEqual(tv._four("e"), "i")
        self.assertEqual(tv._four("i"), "i")
        self.assertEqual(tv._four("o"), "u")
        self.assertEqual(tv._four("u"), "u")
        self.assertEqual(tv._four("ö"), "ü")
        self.assertEqual(tv._four("ü"), "ü")

    def test_last_vowel(self):
        self.assertEqual(tv._last_vowel("konuş"), "u")
        self.assertEqual(tv._last_vowel("başla"), "a")
        self.assertEqual(tv._last_vowel("gör"), "ö")


class TestSimdiki(unittest.TestCase):
    def test_gelmek(self):
        self.assertEqual(forms("gelmek", "simdiki"),
                         ["geliyorum", "geliyorsun", "geliyor",
                          "geliyoruz", "geliyorsunuz", "geliyorlar"])

    def test_vowel_final_stems(self):
        self.assertEqual(forms("okumak", "simdiki")[2], "okuyor")
        self.assertEqual(forms("başlamak", "simdiki")[2], "başlıyor")
        self.assertEqual(forms("uyumak", "simdiki")[2], "uyuyor")
        self.assertEqual(forms("demek", "simdiki")[2], "diyor")
        self.assertEqual(forms("yemek", "simdiki")[2], "yiyor")
        self.assertEqual(forms("söylemek", "simdiki")[2], "söylüyor")

    def test_mutation_before_yor(self):
        self.assertEqual(forms("gitmek", "simdiki")[2], "gidiyor")
        self.assertEqual(forms("etmek", "simdiki")[2], "ediyor")
        self.assertEqual(forms("tatmak", "simdiki")[2], "tadıyor")
        self.assertEqual(forms("gütmek", "simdiki")[2], "güdüyor")

    def test_multi_syllable(self):
        self.assertEqual(forms("konuşmak", "simdiki")[2], "konuşuyor")
        self.assertEqual(forms("çalışmak", "simdiki")[2], "çalışıyor")


class TestAorist(unittest.TestCase):
    def test_thirteen_exceptions(self):
        # Every one of the 13 takes -Ir, not -Ar.
        want = {
            "almak": "alır", "bilmek": "bilir", "bulmak": "bulur",
            "gelmek": "gelir", "görmek": "görür", "kalmak": "kalır",
            "olmak": "olur", "ölmek": "ölür", "sanmak": "sanır",
            "varmak": "varır", "vermek": "verir", "vurmak": "vurur",
            "durmak": "durur",
        }
        for inf, third in want.items():
            with self.subTest(inf=inf):
                self.assertEqual(forms(inf, "aorist")[2], third)

    def test_regular_monosyllabic(self):
        self.assertEqual(forms("yazmak", "aorist")[2], "yazar")
        self.assertEqual(forms("gitmek", "aorist")[2], "gider")
        self.assertEqual(forms("etmek", "aorist")[2], "eder")
        self.assertEqual(forms("tatmak", "aorist")[2], "tadar")
        self.assertEqual(forms("gütmek", "aorist")[2], "güder")
        self.assertEqual(forms("içmek", "aorist")[2], "içer")
        self.assertEqual(forms("açmak", "aorist")[2], "açar")
        self.assertEqual(forms("koşmak", "aorist")[2], "koşar")
        self.assertEqual(forms("sevmek", "aorist")[2], "sever")
        self.assertEqual(forms("koymak", "aorist")[2], "koyar")
        self.assertEqual(forms("duymak", "aorist")[2], "duyar")

    def test_vowel_final(self):
        self.assertEqual(forms("okumak", "aorist")[2], "okur")
        self.assertEqual(forms("başlamak", "aorist")[2], "başlar")
        self.assertEqual(forms("demek", "aorist")[2], "der")
        self.assertEqual(forms("yemek", "aorist")[2], "yer")
        self.assertEqual(forms("uyumak", "aorist")[2], "uyur")
        self.assertEqual(forms("anlamak", "aorist")[2], "anlar")

    def test_multi_syllable(self):
        self.assertEqual(forms("konuşmak", "aorist")[2], "konuşur")
        self.assertEqual(forms("çalışmak", "aorist")[2], "çalışır")
        self.assertEqual(forms("kapatmak", "aorist")[2], "kapatır")
        self.assertEqual(forms("bırakmak", "aorist")[2], "bırakır")
        self.assertEqual(forms("öğretmek", "aorist")[2], "öğretir")

    def test_persons(self):
        self.assertEqual(forms("gelmek", "aorist"),
                         ["gelirim", "gelirsin", "gelir",
                          "geliriz", "gelirsiniz", "gelirler"])
        self.assertEqual(forms("okumak", "aorist"),
                         ["okurum", "okursun", "okur",
                          "okuruz", "okursunuz", "okurlar"])
        self.assertEqual(forms("başlamak", "aorist"),
                         ["başlarım", "başlarsın", "başlar",
                          "başlarız", "başlarsınız", "başlarlar"])


class TestPast(unittest.TestCase):
    def test_di_after_voiced(self):
        self.assertEqual(forms("gelmek", "past")[2], "geldi")
        self.assertEqual(forms("okumak", "past")[2], "okudu")
        self.assertEqual(forms("başlamak", "past")[2], "başladı")
        self.assertEqual(forms("demek", "past")[2], "dedi")
        self.assertEqual(forms("yemek", "past")[2], "yedi")
        self.assertEqual(forms("sevmek", "past")[2], "sevdi")
        self.assertEqual(forms("görmek", "past")[2], "gördü")
        self.assertEqual(forms("bilmek", "past")[2], "bildi")
        self.assertEqual(forms("kalmak", "past")[2], "kaldı")

    def test_ti_after_voiceless(self):
        self.assertEqual(forms("gitmek", "past")[2], "gitti")
        self.assertEqual(forms("etmek", "past")[2], "etti")
        self.assertEqual(forms("konuşmak", "past")[2], "konuştu")
        self.assertEqual(forms("koşmak", "past")[2], "koştu")
        self.assertEqual(forms("açmak", "past")[2], "açtı")
        self.assertEqual(forms("kapatmak", "past")[2], "kapattı")
        self.assertEqual(forms("anlatmak", "past")[2], "anlattı")
        self.assertEqual(forms("unutmak", "past")[2], "unuttu")
        self.assertEqual(forms("içmek", "past")[2], "içti")
        self.assertEqual(forms("seçmek", "past")[2], "seçti")

    def test_persons(self):
        self.assertEqual(forms("gelmek", "past"),
                         ["geldim", "geldin", "geldi",
                          "geldik", "geldiniz", "geldiler"])
        self.assertEqual(forms("okumak", "past"),
                         ["okudum", "okudun", "okudu",
                          "okuduk", "okudunuz", "okudular"])


class TestMis(unittest.TestCase):
    def test_forms(self):
        self.assertEqual(forms("gelmek", "mis")[2], "gelmiş")
        self.assertEqual(forms("gitmek", "mis")[2], "gitmiş")
        self.assertEqual(forms("okumak", "mis")[2], "okumuş")
        self.assertEqual(forms("başlamak", "mis")[2], "başlamış")
        self.assertEqual(forms("konuşmak", "mis")[2], "konuşmuş")
        self.assertEqual(forms("etmek", "mis")[2], "etmiş")
        self.assertEqual(forms("demek", "mis")[2], "demiş")
        self.assertEqual(forms("yemek", "mis")[2], "yemiş")

    def test_persons_need_vowel(self):
        # -miş ends in a consonant, so person suffixes take -Im.
        self.assertEqual(forms("gelmek", "mis"),
                         ["gelmişim", "gelmişsin", "gelmiş",
                          "gelmişiz", "gelmişsiniz", "gelmişler"])
        self.assertEqual(forms("okumak", "mis")[0], "okumuşum")


class TestFuture(unittest.TestCase):
    def test_forms(self):
        self.assertEqual(forms("gelmek", "future")[2], "gelecek")
        self.assertEqual(forms("gitmek", "future")[2], "gidecek")
        self.assertEqual(forms("etmek", "future")[2], "edecek")
        self.assertEqual(forms("okumak", "future")[2], "okuyacak")
        self.assertEqual(forms("başlamak", "future")[2], "başlayacak")
        self.assertEqual(forms("konuşmak", "future")[2], "konuşacak")
        self.assertEqual(forms("demek", "future")[2], "diyecek")
        self.assertEqual(forms("yemek", "future")[2], "yiyecek")

    def test_k_to_g_before_vowel_suffix(self):
        self.assertEqual(forms("gelmek", "future"),
                         ["geleceğim", "geleceksin", "gelecek",
                          "geleceğiz", "geleceksiniz", "gelecekler"])
        self.assertEqual(forms("okumak", "future")[0], "okuyacağım")
        self.assertEqual(forms("okumak", "future")[3], "okuyacağız")
        self.assertEqual(forms("yemek", "future")[0], "yiyeceğim")

    def test_e_narrowing(self):
        # de-/ye- narrow e -> i before a vowel-initial suffix.
        self.assertEqual(forms("demek", "future"),
                         ["diyeceğim", "diyeceksin", "diyecek",
                          "diyeceğiz", "diyeceksiniz", "diyecekler"])
        self.assertEqual(forms("yemek", "future"),
                         ["yiyeceğim", "yiyeceksin", "yiyecek",
                          "yiyeceğiz", "yiyeceksiniz", "yiyecekler"])

    def test_no_narrowing_in_negative(self):
        # The -me/-ma negative stem keeps e: demeyecek, yemeyecek.
        self.assertEqual(forms("demek", "future", True)[2], "demeyecek")
        self.assertEqual(forms("demek", "future", True)[0], "demeyeceğim")
        self.assertEqual(forms("yemek", "future", True)[2], "yemeyecek")
        self.assertEqual(forms("yemek", "future", True)[0], "yemeyeceğim")


class TestImperative(unittest.TestCase):
    def test_forms(self):
        self.assertEqual(forms("gelmek", "imperative"),
                         ["gel", "gelin", "geliniz"])
        self.assertEqual(forms("okumak", "imperative"),
                         ["oku", "okuyun", "okuyunuz"])
        self.assertEqual(forms("başlamak", "imperative"),
                         ["başla", "başlayın", "başlayınız"])
        self.assertEqual(forms("gitmek", "imperative"),
                         ["git", "gidin", "gidiniz"])
        self.assertEqual(forms("etmek", "imperative"),
                         ["et", "edin", "ediniz"])
        self.assertEqual(forms("demek", "imperative"),
                         ["de", "deyin", "deyiniz"])
        self.assertEqual(forms("yemek", "imperative"),
                         ["ye", "yiyin", "yiyiniz"])
        self.assertEqual(forms("konuşmak", "imperative"),
                         ["konuş", "konuşun", "konuşunuz"])


class TestNegative(unittest.TestCase):
    def test_simdiki(self):
        self.assertEqual(forms("gelmek", "simdiki", True)[2], "gelmiyor")
        self.assertEqual(forms("okumak", "simdiki", True)[2], "okumuyor")
        self.assertEqual(forms("başlamak", "simdiki", True)[2], "başlamıyor")
        self.assertEqual(forms("gitmek", "simdiki", True)[2], "gitmiyor")

    def test_aorist(self):
        self.assertEqual(forms("gelmek", "aorist", True),
                         ["gelmem", "gelmezsin", "gelmez",
                          "gelmeyiz", "gelmezsiniz", "gelmezler"])
        self.assertEqual(forms("okumak", "aorist", True),
                         ["okumam", "okumazsın", "okumaz",
                          "okumayız", "okumazsınız", "okumazlar"])
        self.assertEqual(forms("konuşmak", "aorist", True)[2], "konuşmaz")

    def test_past_mis_future(self):
        self.assertEqual(forms("gelmek", "past", True)[2], "gelmedi")
        self.assertEqual(forms("okumak", "past", True)[2], "okumadı")
        self.assertEqual(forms("gelmek", "mis", True)[2], "gelmemiş")
        self.assertEqual(forms("gelmek", "future", True)[2], "gelmeyecek")
        self.assertEqual(forms("okumak", "future", True)[2], "okumayacak")
        self.assertEqual(forms("gitmek", "future", True)[0], "gitmeyeceğim")

    def test_negative_imperative(self):
        self.assertEqual(forms("gelmek", "imperative", True),
                         ["gelme", "gelmeyin", "gelmeyiniz"])
        self.assertEqual(forms("okumak", "imperative", True)[1], "okumayın")


class TestCompounds(unittest.TestCase):
    def test_etmek_compounds(self):
        self.assertEqual(forms("yardım etmek", "simdiki")[0], "yardım ediyorum")
        self.assertEqual(forms("yardım etmek", "aorist")[2], "yardım eder")
        self.assertEqual(forms("yardım etmek", "past")[2], "yardım etti")
        self.assertEqual(forms("yardım etmek", "future")[2], "yardım edecek")
        self.assertEqual(forms("kaybetmek", "aorist")[2], "kaybeder")
        self.assertEqual(forms("kaybetmek", "simdiki")[2], "kaybediyor")
        self.assertEqual(forms("kaybetmek", "past")[2], "kaybetti")
        self.assertEqual(forms("kaybetmek", "future")[2], "kaybedecek")
        self.assertEqual(forms("reddetmek", "simdiki")[2], "reddediyor")
        self.assertEqual(forms("reddetmek", "past")[2], "reddetti")
        self.assertEqual(forms("sabretmek", "simdiki")[2], "sabrediyor")
        self.assertEqual(forms("sabretmek", "past")[2], "sabretti")
        self.assertEqual(forms("devam etmek", "aorist")[2], "devam eder")
        self.assertEqual(forms("dans etmek", "past")[2], "dans etti")

    def test_other_compounds(self):
        self.assertEqual(forms("karar vermek", "aorist")[2], "karar verir")
        self.assertEqual(forms("cevap vermek", "past")[2], "cevap verdi")
        self.assertEqual(forms("vazgeçmek", "aorist")[2], "vazgeçer")
        self.assertEqual(forms("vazgeçmek", "simdiki")[2], "vazgeçiyor")
        self.assertEqual(forms("vazgeçmek", "past")[2], "vazgeçti")
        self.assertEqual(forms("vazgeçmek", "future")[0], "vazgeçeceğim")
        self.assertEqual(forms("fotoğraf çekmek", "aorist")[2], "fotoğraf çeker")
        self.assertEqual(forms("tatil yapmak", "aorist")[2], "tatil yapar")
        self.assertEqual(forms("şarkı söylemek", "simdiki")[2], "şarkı söylüyor")


class TestLookup(unittest.TestCase):
    def test_counts(self):
        with open(DATA, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(len(data["verbs"]), 129)
        levels = {}
        for v in data["verbs"]:
            levels[v["level"]] = levels.get(v["level"], 0) + 1
        self.assertEqual(levels, {"A1": 62, "A2": 41, "B1": 26})

    def test_unknown_verb(self):
        self.assertIsNone(tv.lookup("zıplamak"))
        self.assertIn("gelmek", tv.suggest("gel"))

    def test_all_bases_resolve(self):
        for v in tv.VERBS.values():
            base = v.get("base", v["inf"])
            self.assertIn(base, tv.VERBS)

    def test_full_paradigm_sweep(self):
        # Every verb conjugates in every tense, both polarities, no crash,
        # no empty form, and imperative always has exactly 3 forms.
        for inf, v in tv.VERBS.items():
            with self.subTest(verb=inf):
                for t in tv.TENSES:
                    for neg in (False, True):
                        fs = tv.conjugate(v, t, neg)
                        self.assertTrue(all(fs))
                        if t == "imperative":
                            self.assertEqual(len(fs), 3)
                        else:
                            self.assertEqual(len(fs), 6)


class TestCheck(unittest.TestCase):
    def test_clean(self):
        for s in ["Ben geliyorum", "Ben eve gidiyorum", "O geldi",
                  "Biz konuşuyoruz", "Sen gel", "Siz gelin",
                  "Onlar okudular", "Ben gelmiyorum", "O gitmiş",
                  "Biz geleceğiz", "Sen okursun",
                  "Siz deyin", "Siz yiyin", "O diyecek", "O yiyecek"]:
            with self.subTest(s=s):
                self.assertEqual(tv.check_sentence(s), [])

    def test_wrong_person(self):
        f = tv.check_sentence("Ben geliyorsun")
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["want"], "Ben geliyorum")
        f = tv.check_sentence("Sen geliyorum")
        self.assertEqual(f[0]["want"], "Sen geliyorsun")
        f = tv.check_sentence("O geldin")
        self.assertEqual(f[0]["want"], "O geldi")

    def test_aorist_exception(self):
        f = tv.check_sentence("Ben gelerim")
        self.assertEqual(f[0]["want"], "Ben gelirim")
        self.assertIn("۱۳", f[0]["message"])
        f = tv.check_sentence("O geler")
        self.assertEqual(f[0]["want"], "O gelir")
        f = tv.check_sentence("Sen alarsın")
        self.assertEqual(f[0]["want"], "Sen alırsın")

    def test_mutation(self):
        f = tv.check_sentence("Ben gitiyorum")
        self.assertEqual(f[0]["want"], "Ben gidiyorum")
        f = tv.check_sentence("O gitecek")
        self.assertEqual(f[0]["want"], "O gidecek")
        f = tv.check_sentence("Ben gitirim")
        self.assertEqual(f[0]["want"], "Ben giderim")
        f = tv.check_sentence("O etiyor")
        self.assertEqual(f[0]["want"], "O ediyor")

    def test_missed_e_narrowing(self):
        f = tv.check_sentence("O yeyecek")
        self.assertEqual(f[0]["want"], "O yiyecek")
        f = tv.check_sentence("Ben deyeceğim")
        self.assertEqual(f[0]["want"], "Ben diyeceğim")

    def test_di_ti(self):
        f = tv.check_sentence("Ben geltim")
        self.assertEqual(f[0]["want"], "Ben geldim")
        f = tv.check_sentence("O gitdi")
        self.assertEqual(f[0]["want"], "O gitti")
        f = tv.check_sentence("Biz okutuk")
        self.assertEqual(f[0]["want"], "Biz okuduk")

    def test_imperative_with_ben(self):
        f = tv.check_sentence("Ben gel")
        self.assertEqual(len(f), 1)
        self.assertNotIn("want", f[0])

    def test_usage_errors(self):
        self.assertEqual(tv.check_sentence("geliyorum")[0]["error"], "usage")
        self.assertEqual(tv.check_sentence("Merhaba")[0]["error"], "usage")

    def test_unknown_verb_no_finding(self):
        # Conservative: a form we cannot decide is left alone.
        self.assertEqual(tv.check_sentence("Ben zıplıyorum"), [])


class TestQuizAnki(unittest.TestCase):
    def test_quiz_seeded(self):
        a = tv.quiz_questions(5, seed=42)
        b = tv.quiz_questions(5, seed=42)
        self.assertEqual(a, b)
        self.assertEqual(len(a), 5)
        for q in a:
            self.assertEqual(q["want"], tv.conjugate(tv.lookup(q["verb"]),
                                                     q["tense"])[q["person"]])

    def test_anki_counts(self):
        self.assertEqual(len(tv.anki_rows()), 129 * 2 * 6)
        self.assertEqual(len(tv.anki_rows(level="A1")), 62 * 2 * 6)
        self.assertEqual(len(tv.anki_rows(tenses=("aorist",))), 129 * 6)
        front, back = tv.anki_rows()[0]
        self.assertIn("\t", front + "\t" + back)


class TestCLI(unittest.TestCase):
    def test_conjugate_ok(self):
        p = run("conjugate", "gelmek", "--tense", "past")
        self.assertEqual(p.returncode, 0)
        self.assertIn("geldim", p.stdout)
        self.assertIn("gelmedim", p.stdout)

    def test_conjugate_json(self):
        p = run("conjugate", "gitmek", "--json")
        self.assertEqual(p.returncode, 0)
        data = json.loads(p.stdout)
        self.assertEqual(data["paradigm"]["past"]["Ben"], "gittim")
        self.assertEqual(data["negative"]["future"]["Ben"], "gitmeyeceğim")
        self.assertEqual(data["paradigm"]["imperative"]["sen"], "git")

    def test_conjugate_unknown(self):
        p = run("conjugate", "zıplamak")
        self.assertEqual(p.returncode, 1)
        self.assertIn("zıplamak", p.stderr)

    def test_conjugate_bad_tense(self):
        p = run("conjugate", "gelmek", "--tense", "nope")
        self.assertEqual(p.returncode, 2)

    def test_check_cli(self):
        p = run("check", "Ben gelerim")
        self.assertEqual(p.returncode, 1)
        self.assertIn("Ben gelirim", p.stdout)
        p = run("check", "Ben geliyorum")
        self.assertEqual(p.returncode, 0)

    def test_list(self):
        p = run("list", "--level", "B1")
        self.assertEqual(p.returncode, 0)
        self.assertIn("26 فعل", p.stdout)
        p = run("list", "--exception")
        self.assertIn("gelmek", p.stdout)
        self.assertNotIn("yazmak", p.stdout)

    def test_rules(self):
        p = run("rules", "gelmek")
        self.assertEqual(p.returncode, 0)
        self.assertIn("۱۳ فعل استثنا", p.stdout)
        p = run("rules", "gitmek")
        self.assertIn("gidiyor", p.stdout)
        p = run("rules", "yardım etmek")
        self.assertIn("فعل ترکیبی", p.stdout)

    def test_quiz_cli(self):
        qs = tv.quiz_questions(3, seed=7)
        answers = ",".join(q["want"] for q in qs)
        p = run("quiz", "--n", "3", "--seed", "7", "--answers", answers)
        self.assertEqual(p.returncode, 0)
        self.assertIn("نتیجه: 3 از 3", p.stdout)

    def test_anki_cli(self):
        p = run("anki", "--level", "A1", "--tenses", "aorist")
        self.assertEqual(p.returncode, 0)
        self.assertEqual(len(p.stdout.strip().splitlines()), 62 * 6)


if __name__ == "__main__":
    unittest.main()
