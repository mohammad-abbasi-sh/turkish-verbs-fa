# turkish-verbs-fa — صرف فعل ترکی برای فارسی‌زبان‌ها

یک **Agent Skill** قطعی برای نیمهٔ دیگر گرامر ترکی که فارسی‌زبان‌ها
هر روز با آن گیر می‌کنند: صرف فعل. بعد از
[`deutsch-verbs-fa`](https://github.com/mohammad-abbasi-sh/deutsch-verbs-fa)
(صرف فعل آلمانی)، این دنبالهٔ ترکی آن است — *gelir* در برابر
*geler*، *gidiyor* در برابر *gitiyorum*، *yiyecek* در برابر
*yeyecek*، و انتخاب -di در برابر -ti که ایجنت‌ها حدس می‌زنند و
اشتباه می‌کنند.

فارسی صرف فعل مثل ترکی ندارد: نه پسوند شخص، نه هماهنگی واکه، نه
تغییر ریشه قبل از پسوند واکه‌ای، نه ۱۳ استثنای geniş zaman.
`turkish-verbs-fa` همهٔ صورت‌ها را **قطعی** می‌کند: یک موتور پایتون
بدون وابستگی + فهرست دست‌بررسی‌شدهٔ ۱۲۹ فعل A1 تا B1 (سطح، معنی
فارسی) — با توضیح همه‌چیز به فارسی.

بدون فراخوانی مدل. بدون دانلود. بدون کلید API. فقط کتابخانهٔ استاندارد
پایتون ۳٫۸ به بالا.

## مشکل

```
زبان‌آموز می‌نویسد:  Ben gelerim.        /  O yeyecek.
ایجنت (با حدس):     درست به نظر می‌رسد ✓  ← هر دو غلط‌اند و حالا
                                            زبان‌آموز هر دو را حفظ می‌کند

با turkish-verbs-fa:
$ python3 scripts/turkish_verbs.py check "Ben gelerim"
✗ «gelmek» از ۱۳ فعل استثنای geniş zaman است — درستش: Ben gelirim
  درستش: Ben gelirim

$ python3 scripts/turkish_verbs.py check "O yeyecek"
✗ ریشه «yemek» قبل از پسوند واکه‌ای عوض می‌شود: صورت درست «yiyecek» است، نه «yeyecek».
  درستش: O yiyecek
```

## چه کار می‌کند

| دستور | خروجی |
|---|---|
| `conjugate <verb> [--tense T] [--json]` | صرف کامل — şimdiki (-yor)، geniş (aorist)، گذشته (-di)، -miş، آینده (-ecek)، امری — مثبت و منفی، با معنی فارسی |
| `rules <verb>` | توضیح فارسی الگوی صرف فعل: نوع aorist، تغییر ریشه، باریک‌شدن e→i، -di/-ti، منفی، امری |
| `check "<sentence>"` | خطاهایی را که می‌تواند قطعی تشخیص دهد: شخص اشتباه، aorist اشتباه برای ۱۳ استثنا، ریشهٔ تغییرنیافته، اشتباه -di/-ti، باریک‌شدن فراموش‌شده |
| `quiz [--n 5] [--level A1] [--seed N] [--answers …]` | تمرین تعاملی صرف فعل؛ مجموعه‌های seedدار قابل تکرارند |
| `anki [--level A1] [--tenses simdiki,past] [--out cards.tsv]` | خروجی TSV قابل واردکردن به Anki (پیش‌فرض ۲ زمان × ۶ شخص × ۱۲۹ فعل = ۱٬۵۴۸ کارت) |
| `list [--level A1] [--exception]` | فهرست فعل‌های دست‌بررسی‌شده؛ `--exception` فقط ۱۳ استثنای aorist را نشان می‌دهد |

به‌علاوه یک سرور MCP (`mcp-server/`) که همان موتور را به‌صورت شش
ابزار (`conjugate`، `check_sentence`، `rules`، `quiz`، `anki_export`،
`list_verbs`) برای هر کلاینت MCP در دسترس می‌گذارد.

## چرا قطعی

موتور قواعد واقعی را پیاده می‌کند، نه جدول حفظی برای هر صورت:

- **هماهنگی واکه** — دوطرفه (e/a) و چهارطرفه (ı/i/u/ü)، میانجی `y`
  بعد از ریشهٔ واکه‌ای (`okuyacak`).
- **۱۳ استثنای aorist** — *gelir, alır, bilir…* به‌جای `-Ar`، `-Ir`
  می‌گیرند.
- **تغییر ریشه** — *git → gid, et → ed, tat → tad, güt → güd* فقط
  قبل از پسوند واکه‌ای (*gidiyor* ولی *gitti*).
- **باریک‌شدن de-/ye-** — *diyecek, yiyecek, diyor, yiyor*؛ در امری
  جمع *yiyin* در برابر *deyin* (تنها ناهماهنگی).
- **قاعدهٔ -di/-ti** — بعد از صامت بی‌صدا (FSTKÇŞ) پسوند `-ti` می‌شود:
  *gitti, konuştu*.
- **افعال مرکب** — فقط پایه صرف می‌شود: *yardım ediyorum*،
  *kaybeder*.

۱۲۹ فعل، A1 ‏۶۲ / A2 ‏۴۱ / B1 ‏۲۶. همهٔ صورت‌ها از همین قواعد محاسبه
می‌شوند؛ مجموعهٔ تست ۵۲ مورد موتور (شامل صرف کامل `yemek` و `demek`
که با Wiktionary چک شده) و ۱۰ مورد MCP را پوشش می‌دهد.

## نصب

### Claude Code

```bash
git clone https://github.com/mohammad-abbasi-sh/turkish-verbs-fa.git
cp -r turkish-verbs-fa/skills/turkish-verbs-fa ~/.claude/skills/
```

بعد بپرسید: *«gelmek را صرف کن»* یا *«این جمله را چک کن: Ben gelerim»*.

### Claude.ai

فایل `dist/turkish-verbs-fa-skill.zip` را آپلود کنید (Settings →
Capabilities → Skills → Upload skill). زیپ شامل SKILL.md، موتور،
داده‌ها و مراجع است.

### Cursor

فایل `cursor/turkish-verbs-fa.mdc` را در `.cursor/rules/` پروژه (یا
پوشهٔ قوانین سراسری Cursor) کپی کنید و Cursor را دوباره راه‌اندازی
کنید.

### MCP (هر کلاینت)

```bash
python3 mcp-server/turkish_verbs_mcp_server.py
```

‏stdio ‏JSON-RPC 2.0، چرخهٔ MCP ‏(`initialize` →
`notifications/initialized` → `tools/list` → `tools/call`).

## شروع سریع

```bash
cd skills/turkish-verbs-fa
python3 scripts/turkish_verbs.py conjugate gelmek
python3 scripts/turkish_verbs.py conjugate yemek --tense future
python3 scripts/turkish_verbs.py rules gitmek
python3 scripts/turkish_verbs.py check "Ben gitiyorum"
python3 scripts/turkish_verbs.py quiz --n 5 --level A1 --seed 42
python3 scripts/turkish_verbs.py anki --out cards.tsv
```

## قبل / بعد

```
قبل (با حدس):
  "Ben gelerim"          ✓ درست به نظر می‌رسد
  "O yeyecek"            ✓ درست به نظر می‌رسد
  "Ben gitiyorum"        ✓ درست به نظر می‌رسد

بعد (قطعی):
  Ben gelerim   → Ben gelirim    (‏gelmek استثنای aorist شمارهٔ ۴ است)
  O yeyecek     → O yiyecek      (‏ye- باریک می‌شود: e → i)
  Ben gitiyorum → Ben gidiyorum  (‏git- → gid- قبل از واکه)
```

## تست‌ها

```bash
python3 -m unittest discover -s tests   # 62 تست، همه سبز
```

## نقشهٔ راه

- [ ] رشد فهرست فعل‌های A2/B1 (هدف ۲۵۰ فعل)
- [ ] صورت‌های -ebilmek (توانایی) و -meli/-malı (ضرورت)
- [ ] زمان‌های شرطی (-se) و آرزویی (-e)
- [ ] صورت‌های زمان مرکب (-mişti, -iyordu)
- [ ] پوشش بیشتر در چک‌کنندهٔ جمله (جمله‌های وابسته، ترتیب کلمات)

## مشارکت

فهرست فعل‌ها در `skills/turkish-verbs-fa/data/verbs.json` است. ساختار
را حفظ کنید (`inf`، `fa`، `level` از A1/A2/B1، `base` = مصدر بخش
صرف‌شونده برای افعال مرکب، `vowel_stem` = ریشه قبل از پسوند واکه‌ای
وقتی با ریشهٔ ساده فرق دارد) و پیش از اضافه‌کردن، هر صورت را با
دیکشنری چک کنید.

## مجوز

‏MIT — ببینید [LICENSE](LICENSE).

مرتبط: [deutsch-verbs-fa](https://github.com/mohammad-abbasi-sh/deutsch-verbs-fa)
· [deutsch-prepositions-fa](https://github.com/mohammad-abbasi-sh/deutsch-prepositions-fa)
· [deutsch-fa](https://github.com/mohammad-abbasi-sh/deutsch-fa)
· [almanibama.ir](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
