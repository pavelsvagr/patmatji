# patmatji

<img src="assets/avatar.jpeg" width="320" alt="Jak jest v bibli psáno: Drž piču">

Skill pro Claude Code. Napíšeš `/patmatji` a dostaneš sprostý Pat a Mat meme.

- `/patmatji` vrátí buď náhodný hotový meme z Redditu, nebo vyrobí nový
- `/patmatji deploy v pátek odpoledne` vyrobí nový meme na dané téma
- `/patmatji reddit` vrátí hotový meme z databáze
- `/patmatji new` vždy vyrobí nový

Nový meme vzniká tak, že skill vybere snímek z epizody, napíše k němu hlášku podle toho, co loutka na snímku dělá, a text do obrázku vykreslí. Výsledek otevře a na macOS zkopíruje do schránky.

## Instalace

Potřebuješ [Claude Code](https://claude.com/claude-code), `python3` a [`uv`](https://docs.astral.sh/uv/).

V Claude Code spusť:

```text
/plugin marketplace add pavelsvagr/patmatji
/plugin install patmatji@pavelsvagr
```

Potom napiš `/patmatji`. Při prvním spuštění se skill zeptá, jestli může stáhnout obrázky (asi 250 MB, asi 15 minut), a uloží je do `~/.patmatji`. Stáhnout je můžeš i sám skriptem `skills/patmatji/scripts/setup.sh`.

Obrázky nejsou součástí repozitáře. Memes z Redditu a snímky ze seriálu jsou díla jiných autorů, skripty si je stáhnou k tobě. Přepis textu z memes běží jen na macOS; jinde funguje jen výroba nových memes.

Aktualizace: `/plugin marketplace update pavelsvagr`. Stažená data v `~/.patmatji` zůstanou.

## Jak přidat šablony

```bash
cd skills/patmatji/scripts
uv run extract_frames.py <YouTube ID epizody>   # kandidáti do ~/.patmatji/frames/<id>/
```

Vyber snímky, které za to stojí, a zapiš je do `skills/patmatji/templates.json`: `video` a `t` (sekunda, odpovídá názvu souboru), `crop` (výřez v podílech šířky a výšky), `pos` (kam se vejde text) a `desc` (co je na snímku vidět, podle toho se píše hláška). Pak spusť `uv run extract_frames.py --from-templates`.

Na každé šabloně musí být vidět aspoň jeden z dvojice, Pat nebo Mat. Detaily rukou, rekvizit a prázdné záběry do šablon nepatří, bez loutky meme nedává smysl.

Všechny šablony najednou si prohlédneš přes `python3 gallery.py`: vyrobí `~/.patmatji/templates.html` s výřezy, pozicemi textu a popisy a otevře ji v prohlížeči. S názvy epizod (`python3 gallery.py dilna gril`) ukáže jen šablony z nich.

## Upozornění

Výstupy jsou vulgární, je to účel. Pat a Mat jsou dílo studia AIF a Patmat film, tenhle projekt s nimi nemá nic společného.
