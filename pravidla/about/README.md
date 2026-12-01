# Floorball Rules 2026 EN/CZ

English–Czech study material for the **Floorball Rules of the Game 2026**.
Anglicko-český přehled **Pravidel florbalu 2026** pro výuku pravidel a odborné terminologie v angličtině.

**Web app · Aplikace:** https://matticf.github.io/pravidla2026/pravidla/

## Obsah · Contents

| Složka | Co obsahuje |
|---|---|
| `pravidla/` | Webová aplikace (`index.html`, `rules.json`), spouští se přímo na adrese výše: fulltextové vyhledávání (CZ i EN), seskupení podle následku přestupku (vhazování → trest do konce utkání), tahák přestupků, signály 801–923, slovníček EN–CZ. Bílá a modrá verze. |
| `pravidla/about/pdf/` | Výukový přehled v PDF (A4, 64 stran): v pořadí IFF Rules of the Game, u každého bodu úplné anglické znění a pod ním české znění s výkladem. |
| `pravidla/about/sources/` | Převedená pravidla v Markdownu: `pravidla-florbalu-2026.md` (CZ, vč. oprav z kap. 12) a `iff-rules-2026.md` (IFF). `**507.8**` = znění pravidla, řádky `>` = výklad. |
| `pravidla/about/scripts/` | Skripty, které z `about/sources/` sestaví PDF i data aplikace. |
| `../fonts/` | Písmo Geogrotesque, společné s webem Florbal srozumitelně. |

## Spuštění aplikace

Veřejně: https://matticf.github.io/pravidla2026/pravidla/ (GitHub Pages z větve `main`, repozitář `matticf/pravidla2026`). Lokálně ji otevřete přes server spuštěný v kořeni repozitáře, protože načítá `rules.json` a písmo z `../fonts`:

```bash
python3 -m http.server 8000
# http://localhost:8000/pravidla/
```

Vyhledávání nebere ohled na diakritiku a zvládá část českých koncovek („brankoviště“ najde i „brankovišti“). Číslo pravidla (`507`), bodu (`507.8`) nebo signálu (`912`) filtruje přímo. Každý bod má odkaz `#bod-507-8`.

## Sestavení PDF a dat

Potřeba: Python 3, Node.js a [Playwright](https://playwright.dev) s Chromiem.

Spouštějte ze složky `pravidla/`:

```bash
python3 about/scripts/parse.py        # about/sources/*.md -> build/data.json
python3 about/scripts/build_html.py   # -> build/guide.html, build/processed.json
node about/scripts/render.js          # -> about/pdf/Pravidla-florbalu-2026-EN-CZ-vyukovy-prehled.pdf
python3 about/scripts/build_app.py    # -> rules.json
```

Aplikace používá písmo Geogrotesque ze složky `../fonts` (stejné jako Florbal srozumitelně). PDF má Geogrotesque v nadpisech; pro sestavení zkopírujte řezy do `pravidla/build/fonts/` pod názvy `G-400.woff2`, `G-500.woff2`, `G-600.woff2`, `G-700.woff2` (kurzívy `G-400i`, `G-600i` v repozitáři nejsou).

## Zdroje · Sources

- **IFF Rules of the Game 2026**, Rules and Interpretations, valid from 1st July 2026. © International Floorball Federation.
- **Pravidla florbalu a jejich výklad**, edice 2026, Český florbal, platná od 1. 7. 2026, včetně kap. 12 Opravy pravidel (22. 6. 2026).

Rozhoduje české znění. Odchylky mezi zněními jsou v aplikaci i v PDF vyznačeny poznámkou u dotčeného bodu (např. 605.27 jen v českém znění, signály u 605.1–605.3, nadpis 613).

Kontakt k výkladu pravidel: pravidla@ceskyflorbal.cz
