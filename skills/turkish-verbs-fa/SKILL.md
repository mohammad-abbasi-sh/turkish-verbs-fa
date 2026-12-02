---
name: turkish-verbs-fa
description: Turkish verb conjugation for Persian speakers — conjugate any verb (şimdiki zaman -yor, geniş zaman aorist, geçmiş zaman -di, -miş geçmişi, gelecek zaman -ecek, emir) with a deterministic zero-dependency tool, handle vowel harmony, the 13 aorist exceptions, stem mutations (git→gid, et→ed) and the de-/ye- e→i narrowing, check a learner's Turkish sentence for verb-form errors, drill with quizzes, and export Anki cards. Use when writing or correcting Turkish for Persian-speaking learners, when an agent must not guess a verb form, or when building Turkish-learning features. Never guess a conjugation — look it up.
---

# Turkish verb conjugation for Persian speakers — look it up, never guess it

Persian has no verb conjugation like Turkish's: every Turkish verb
changes its form by person and tense, vowels harmonize with the stem,
thirteen common verbs break the aorist rule, four stems mutate before
vowel-initial suffixes, and `demek`/`yemek` narrow their stem vowel
(`diyecek`, `yiyecek`). Agents answering from memory get these forms
wrong constantly, and a wrong form memorized once is hard to unlearn.
This skill makes conjugation **deterministic**: a zero-dependency
engine plus a hand-checked A1–B1 verb list (129 verbs — level and
Persian gloss), with every explanation in Persian.

## The contract

1. **Never guess a verb form.** When Turkish text is on the table, run
   the bundled tool (pure stdlib, no downloads, no API):

   ```bash
   python3 scripts/turkish_verbs.py conjugate <verb> [--tense T] [--json]
   ```

   It prints the full paradigm — şimdiki zaman, geniş zaman, geçmiş
   zaman, -miş geçmişi, gelecek zaman and emir — in positive and
   negative, with the Persian gloss. Compound verbs keep their prefix
   in place (`yardım ediyorum`, `kaybeder`). If the verb is not in
   the curated list, the tool says so and suggests near matches —
   then check a dictionary. Exit codes: `0` = conjugated ·
   `1` = verb not in the list · `2` = usage error.

2. **Explain the pattern, honestly.** Every verb carries its level and
   its Persian gloss; the engine encodes vowel harmony (2-way e/a,
   4-way ı/i/u/ü), the 13 aorist exceptions, the four stem mutations
   and the de-/ye- narrowing. Use `rules` to get the Persian
   explanation:

   ```bash
   python3 scripts/turkish_verbs.py rules gelmek
   python3 scripts/turkish_verbs.py rules gitmek     # git->gid before vowels
   python3 scripts/turkish_verbs.py rules yemek      # ye- narrows: yiyecek, yiyin
   python3 scripts/turkish_verbs.py rules demek      # de- narrows, except deyin
   python3 scripts/turkish_verbs.py rules yardım etmek  # compound: prefix stays
   ```

   See `references/conjugation-tables.md` for the full endings tables
   and `references/tense-guide.md` for when each tense is used and the
   common traps.

3. **Check learner sentences conservatively.** The checker only flags
   what it can decide — a wrong person (`Ben geliyorsun` →
   `Ben geliyorum`), a wrong aorist for one of the 13 exceptions
   (`Ben gelerim` → `Ben gelirim`), an unmutated stem
   (`Ben gitiyorum` → `Ben gidiyorum`), a -di/-ti confusion
   (`Ben geltim` → `Ben geldim`), a missed e→i narrowing
   (`O yeyecek` → `O yiyecek`):

   ```bash
   python3 scripts/turkish_verbs.py check "Ben gelerim" [--json]
   # → «gelmek» از ۱۳ فعل استثنای geniş zaman است — درستش: Ben gelirim
   ```

   Exit codes: `0` = no findings · `1` = findings · `2` = usage error.
   **No finding is not a proof of correctness** — say that when
   reporting. Word order, subordinate clauses and vocabulary are out of
   scope; the checker only judges verb forms it can decide.

4. **Drill and export.** `quiz [--n 5] [--level A1] [--seed N]
   [--answers a,b,c]` runs an interactive drill (seeded sets are
   reproducible); `anki [--level A1] [--tenses simdiki,past]
   [--out cards.tsv]` exports the whole list as Anki-importable TSV
   (front: infinitive + Persian gloss + tense + person, back: the
   correct form).

## Know the limits — and say them

- The curated list is A1–B1 core vocabulary (129 verbs, v1.0.0). It does
  not replace a dictionary or a conjugator for verbs outside it.
- The sentence checker is deliberately conservative: it handles simple
  sentences (pronoun + finite form, pronoun + wrong form from the
  error index). Complex sentences are left alone rather than guessed.
- The imperative has no 1st-person forms (ben/biz) — the tool returns
  the three real forms (sen / siz / resmi) instead of inventing any.
- Compound verbs conjugate only their base (`yardım etmek` →
  `yardım ediyorum`); the tool knows the base of each listed compound.
- This is a deterministic reference, not a teacher: it cannot judge
  style, word choice or whether a sentence sounds natural.

## Layout

- `scripts/turkish_verbs.py` — the engine (conjugation, rules, checker,
  quiz, Anki export). Loads `data/verbs.json` relative to itself.
- `data/verbs.json` — the hand-checked verb list. Contributions welcome:
  keep the schema (`inf`, `fa`, `level` ∈ A1/A2/B1, `base` = infinitive
  of the conjugated part for compounds, `vowel_stem` = stem before
  vowel-initial suffixes when it differs from the plain stem), and
  verify every form against a dictionary before adding.
- `references/conjugation-tables.md` — the full endings tables
  (vowel harmony, aorist, -di/-ti, -yor, future, imperative, negatives).
- `references/tense-guide.md` — when to use each tense, the 13 aorist
  exceptions, stem mutations, the de-/ye- narrowing, and the common
  traps.
