---
name: patmatji
description: Vrátí sprostý Pat a Mat meme. Buď náhodný hotový z databáze stažené z Redditu, nebo nově vyrobený (snímek z epizody + krátká vulgární hláška). Použij, když uživatel napíše /patmatji, chce Pat a Mat meme, nebo chce na něco zareagovat Patem a Matem.
argument-hint: "[téma | reddit | new]"
---

# /patmatji

Vrať uživateli jeden Pat a Mat meme jako obrázek. Nevysvětluj vtip, nekomentuj, neomlouvej se za jazyk. Výstupem je obrázek a jedna řádka.

Skripty jsou ve složce `scripts/` vedle tohoto souboru (`${CLAUDE_SKILL_DIR}/scripts`). Potřebují `python3` a `uv`.

## Režimy podle argumentu

| Argument | Co udělat |
|---|---|
| nic | `python3 "${CLAUDE_SKILL_DIR}/scripts/pick.py" auto` a řiď se polem `mode` ve výstupu |
| `reddit` | `python3 "${CLAUDE_SKILL_DIR}/scripts/pick.py" reddit` |
| `new` | `python3 "${CLAUDE_SKILL_DIR}/scripts/pick.py" templates` |
| cokoli jiného | je to téma nebo situace: `python3 "${CLAUDE_SKILL_DIR}/scripts/pick.py" templates -n 8` a udělej nový meme na to téma |

Když chybí `data/templates.json` nebo `data/reddit/index.json`, databáze ještě není stažená: řekni to a odkaž na „Naplnění databáze" níže.

## mode = reddit

Výstup obsahuje `image`, `text` a `source`. Zavolej `"${CLAUDE_SKILL_DIR}/scripts/show.sh" <image>` a napiš jen zdroj (odkaz na Reddit).

## mode = new

Výstup obsahuje `templates` (náhodné šablony) a `examples` (náhodné hlášky z existujících memes, slouží jako ladička stylu, neopisuj je).

1. Vyber jednu šablonu. Čti `desc`: kdo je na snímku, co drží, jaké dělá gesto.
2. Napiš hlášku podle pravidel níže. Hláška musí vycházet z toho, co je na snímku vidět.
3. Vyrenderuj:
   ```bash
   uv run -q "${CLAUDE_SKILL_DIR}/scripts/render.py" --image <image> --crop <crop> --caption "<pozice>|<text>" --out "${CLAUDE_SKILL_DIR}/out/$(date +%Y%m%d-%H%M%S).jpg"
   ```
   Pozici ber z pole `pos` šablony (mřížka `tl t tr / l c r / bl b br`). Dvoudílný vtip má dva `--caption` (typicky `t` a `b`). Zhruba u každého třetího přidej `--crusty`.
4. Zavolej `"${CLAUDE_SKILL_DIR}/scripts/show.sh" <výstup>`.
5. Odpověz jednou řádkou s cestou k souboru. Nic dalšího.

## Jak se píše Pat a Mat hláška

Žánr: jeden snímek, na něm Pat nebo Mat v nějakém gestu a krátká sprostá věta, kterou jako by říkal tomu, kdo se na obrázek dívá. Používá se jako reakce v chatu.

- **Délka:** 2 až 8 slov. Jedna věta, výjimečně dvě.
- **Jazyk:** hovorová čeština, klidně moravská nebo slovenská („more", „pyčo", „kokot"). Vulgarity naplno, žádné hvězdičky. Překlep, chybějící čárka nebo hrubka patří ke stylu.
- **Pointa je ve spojení textu s obrázkem.** Text bez obrázku má být skoro o ničem, dohromady vtip.

Osvědčené vzorce:

| Vzorec | Kdy | Příklad z databáze |
|---|---|---|
| „Takhle ti…" + nářadí | drží vrtačku, pilu, kladivo, provaz | „takhle ti rozvrtám piču kundo" |
| výhrůžka rekvizitou | drží cokoli, čím se dá ublížit | „Ještě slovo a projebu ti hlavu mountfieldem" |
| zdvořilost + vulgarita | ukazuje, podává, vysvětluje | „Mohl bys jít prosím do piči? Tady máš trasu" |
| doslovné čtení rekvizity | kniha, mapa, noviny, foťák | „Tady čtu, že si retardovanej", „Vyfotím si tě do sbírky kokotů" |
| klidná úvaha o násilí | zamyšlený, ruka na bradě | „Přemýšlím jestli ti dát přes piču teď nebo potom" |
| rezignace | sedí, leží, kouká do prázdna | „A mám se posrat?", „Piju, abych zapomněl" |
| krátká reakce | detail obličeje | „Co to kurva meleš?", „Drž piču ti říkám" |
| vznešený úvod + pád | slavnostní póza | „Jak jest v bibli psáno / Drž piču" |
| komentář k práci | dílo, nepořádek, katastrofa | „výborně jsi to posral", „První 5G v ČR pičo" |

Když uživatel zadá téma (deploy v pátek, code review, porada), hláška ho použije, ale pořád ji říká loutka v tom gestu, které je na snímku.

## Hranice

Terčem je adresát zprávy, situace, práce, kutilství, autorita nebo mluvčí sám. Nepiš vtipy, jejichž pointou je národnost, rasa, etnikum, víra, orientace nebo postižení, a nepiš nic o konkrétních soukromých osobách. Hotové memes tohoto druhu `pick.py` z náhodného výběru vynechává.

## Naplnění databáze

Data nejsou součástí repozitáře, stahují se skripty (z kořene skillu):

```bash
python3 scripts/scrape_reddit.py          # memes z Redditu přes archiv Pullpush, cca 10 minut
uv run scripts/ocr_index.py               # přepis textu (jen macOS)
uv run scripts/extract_frames.py --from-templates   # snímky z epizod pro šablony v data/templates.json
```
