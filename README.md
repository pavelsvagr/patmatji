# patmatji

<img src="assets/avatar.jpeg" width="320" alt="Jak jest v bibli psáno: Drž piču">

Skill pro Claude Code. Napíšeš `/patmatji` a dostaneš sprostý Pat a Mat meme.

- `/patmatji` vrátí buď náhodný hotový meme z Redditu, nebo vyrobí nový
- `/patmatji deploy v pátek odpoledne` vyrobí nový meme na dané téma
- `/patmatji reddit` vrátí hotový meme z databáze
- `/patmatji new` vždy vyrobí nový

Nový meme vzniká tak, že skill vybere snímek z epizody, napíše k němu hlášku podle toho, co loutka na snímku dělá, a text do obrázku vykreslí. Výsledek otevře a na macOS zkopíruje do schránky.

## Instalace

Potřebuješ `python3` a [`uv`](https://docs.astral.sh/uv/). OCR krok funguje jen na macOS.

```bash
git clone <url tohoto repa>
cp -r patmatji/.claude/skills/patmatji ~/.claude/skills/
cd ~/.claude/skills/patmatji
python3 scripts/scrape_reddit.py                   # memes z Redditu, cca 10 minut, cca 220 MB
uv run scripts/ocr_index.py                        # přepis textu z memes
uv run scripts/extract_frames.py --from-templates  # snímky z epizod pro šablony
```

Obrázky nejsou součástí repozitáře. Memes z Redditu a snímky ze seriálu jsou díla jiných autorů, skripty si je stáhnou k tobě.

## Jak přidat šablony

```bash
uv run scripts/extract_frames.py <YouTube ID epizody>   # kandidáti do data/frames/<id>/
```

Vyber snímky, které za to stojí, a zapiš je do `data/templates.json`: `video` a `t` (sekunda, odpovídá názvu souboru), `crop` (výřez v podílech šířky a výšky), `pos` (kam se vejde text) a `desc` (co je na snímku vidět, podle toho se píše hláška).

## Upozornění

Výstupy jsou vulgární, je to účel. Pat a Mat jsou dílo studia AIF a Patmat film, tenhle projekt s nimi nemá nic společného.
