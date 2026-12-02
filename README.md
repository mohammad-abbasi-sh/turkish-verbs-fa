# turkish-verbs-fa — Turkish verb conjugation for Persian speakers

A **deterministic Agent Skill** for the half of Turkish grammar that
trips Persian speakers every day: verb conjugation. Persian has no
conjugation like Turkish's — no person endings, no stem-vowel
changes, no vowel harmony, no -di/-ti choice — so learners (and
agents) guess, and the guess sticks. `turkish-verbs-fa` makes every
form **computable**: a zero-dependency Python engine + a hand-checked
A1–B1 verb list (129 verbs with level and Persian gloss), with
everything explained in Persian.

No model calls. No downloads. No API keys. Just Python 3.8+ stdlib.

## The problem

```
Learner writes:   Ben gelerim.        /  O yeyecek.
Agent (guessing): looks fine ✓         ← both are wrong, and now the
                                        learner memorizes both

With turkish-verbs-fa:
$ python3 scripts/turkish_verbs.py check "Ben gelerim"
✗ «gelmek» از ۱۳ فعل استثنای geniş zaman است — درستش: Ben gelirim
  درستش: Ben gelirim

$ python3 scripts/turkish_verbs.py check "O yeyecek"
✗ ریشه «yemek» قبل از پسوند واکه‌ای عوض می‌شود: صورت درست «yiyecek» است، نه «yeyecek».
  درستش: O yiyecek
```

## What it does

| Command | What you get |
|---|---|
| `conjugate <verb> [--tense T] [--json]` | Full paradigm — şimdiki (-yor), geniş (aorist), geçmiş (-di), -miş, gelecek (-ecek), emir — positive and negative, with the Persian gloss |
| `rules <verb>` | Persian explanation of the verb's pattern: aorist type, mutations, narrowing, -di/-ti, negatives, imperatives |
| `check "<sentence>"` | Flags what it can decide: wrong person, wrong aorist exception, unmutated stem, -di/-ti confusion, missed e→i narrowing |
| `quiz [--n 5] [--level A1] [--seed N] [--answers …]` | Interactive conjugation drill, seeded sets reproducible |
| `anki [--level A1] [--tenses simdiki,past] [--out cards.tsv]` | Anki-importable TSV (default 2 tenses × 6 persons × 129 verbs = 1,548 cards) |
| `list [--level A1] [--exception]` | The curated verb list; `--exception` shows only the 13 aorist exceptions |

Plus an MCP server (`mcp-server/`) exposing the same engine as six
tools (`conjugate`, `check_sentence`, `rules`, `quiz`, `anki_export`,
`list_verbs`) for any MCP client.

## Why deterministic

The engine encodes the real rules, not a table lookup for every
form:

- **Vowel harmony** — 2-way (e/a) and 4-way (ı/i/u/ü), buffer `y`
  after vowel-final stems (`okuyacak`).
- **The 13 aorist exceptions** — *gelir, alır, bilir…* take `-Ir`,
  not `-Ar`.
- **Stem mutations** — *git → gid, et → ed, tat → tad, güt → güd*
  before vowel-initial suffixes only (*gidiyor* but *gitti*).
- **The de-/ye- narrowing** — *diyecek, yiyecek, diyor, yiyor*;
  imperative plural *yiyin* vs *deyin* (the one asymmetry).
- **-di/-ti rule** — `-ti` after voiceless consonants (FSTKÇŞ):
  *gitti, konuştu*.
- **Compounds** — only the base conjugates: *yardım ediyorum*,
  *kaybeder*.

129 verbs, A1 62 / A2 41 / B1 26. Every form is computed from these
rules; the test suite checks 52 engine cases (including full
paradigms of `yemek` and `demek` verified against Wiktionary) and
10 MCP cases.

## Install

### Claude Code

```bash
git clone https://github.com/mohammad-abbasi-sh/turkish-verbs-fa.git
cp -r turkish-verbs-fa/skills/turkish-verbs-fa ~/.claude/skills/
```

Then ask: *"conjugate gelmek"* or *"check this sentence: Ben gelerim"*.

### Claude.ai

Upload `dist/turkish-verbs-fa-skill.zip` (Settings → Capabilities →
Skills → Upload skill). The zip contains the SKILL.md, the engine,
the data and the references.

### Cursor

Copy `cursor/turkish-verbs-fa.mdc` into your project's
`.cursor/rules/` directory (or your global Cursor rules folder) and
restart Cursor.

### MCP (any client)

```bash
python3 mcp-server/turkish_verbs_mcp_server.py
```

Stdio JSON-RPC 2.0, MCP lifecycle (`initialize` →
`notifications/initialized` → `tools/list` → `tools/call`).

## Quick start

```bash
cd skills/turkish-verbs-fa
python3 scripts/turkish_verbs.py conjugate gelmek
python3 scripts/turkish_verbs.py conjugate yemek --tense future
python3 scripts/turkish_verbs.py rules gitmek
python3 scripts/turkish_verbs.py check "Ben gitiyorum"
python3 scripts/turkish_verbs.py quiz --n 5 --level A1 --seed 42
python3 scripts/turkish_verbs.py anki --out cards.tsv
```

## Before / after

```
Before (guessing):
  "Ben gelerim"          ✓ looks fine
  "O yeyecek"            ✓ looks fine
  "Ben gitiyorum"        ✓ looks fine

After (deterministic):
  Ben gelerim   → Ben gelirim    (gelmek is aorist exception #4)
  O yeyecek     → O yiyecek      (ye- narrows e → i)
  Ben gitiyorum → Ben gidiyorum  (git- → gid- before a vowel)
```

## Tests

```bash
python3 -m unittest discover -s tests   # 62 tests, all passing
```

## Roadmap

- [ ] A2/B1 verb list growth (target 250 verbs)
- [ ] -ebilmek ability forms and -meli/-malı necessity
- [ ] Conditional (-se) and optative (-e) tenses
- [ ] Compound-tense forms (-mişti, -iyordu)
- [ ] More sentence-checker coverage (subordinate clauses, word order)

## Contributing

The verb list lives in `skills/turkish-verbs-fa/data/verbs.json`.
Keep the schema (`inf`, `fa`, `level` ∈ A1/A2/B1, `base` = infinitive
of the conjugated part for compounds, `vowel_stem` = stem before
vowel-initial suffixes when it differs from the plain stem) and
verify every form against a dictionary before adding.

## License

MIT — see [LICENSE](LICENSE).

Related: [deutsch-verbs-fa](https://github.com/mohammad-abbasi-sh/deutsch-verbs-fa)
· [deutsch-prepositions-fa](https://github.com/mohammad-abbasi-sh/deutsch-prepositions-fa)
· [deutsch-fa](https://github.com/mohammad-abbasi-sh/deutsch-fa)
· [almanibama.ir](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
