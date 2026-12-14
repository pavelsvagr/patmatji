# patmatji

Skill `/patmatji`, který vrací sprostý Pat a Mat meme: buď náhodný z databáze stažené z Redditu, nebo nově vygenerovaný (screenshot z epizody + krátká hláška).

## Publikace

Repozitář bude zveřejněn jako **public repo na osobním GitHubu autora**. Z toho plyne:

- Žádné tajné údaje, tokeny, interní URL ani firemní věci v repu ani v historii commitů.
- Skill musí jít nainstalovat cizímu člověku: žádné absolutní cesty, závislosti popsané v README.
- Obrázek repozitáře je `assets/avatar.jpeg` (meme „Jak jest v bibli psáno / Drž piču", papež s Patovou hlavou). Je v README; jako GitHub social preview ho musí autor nahrát ručně v Settings repozitáře.
- Stažené memes z Redditu a snímky z epizod jsou cizí autorská díla. Do repa nepatří, skripty je stahují do `~/.patmatji`. Jediná výjimka je `assets/avatar.jpeg`.

## Struktura

Repo je zároveň plugin i jeho marketplace (`.claude-plugin/`). Skill je v `skills/patmatji/`, popis šablon v `skills/patmatji/templates.json`. Stažená data (memes, snímky, výstupy) jsou mimo repo v `~/.patmatji`, cestu určuje `scripts/paths.py`.
