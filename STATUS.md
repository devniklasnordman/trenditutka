# Tila

## Valmis (vaihe 1)
- `collect.py`: Google Trends RSS + Wikipedian katselut, FI + US, testit `tests/`-kansiossa
- `.github/workflows/collect.yml`: päivittäinen ajo
- Ensimmäinen snapshot `data/`-kansiossa

## Vaihe 2 (visualisointi): päätökset 2026-12-12
- Julkaisu: repo julkiseksi ja GitHub Pages juuresta (main). Sivuston oma domain tekee osoitteeksi
  `niklasnordman.com/trenditutka/`. Sivu hakee `data/latest.json`:n suhteellisella polulla, ei tokeneita.
  Repo on yhä yksityinen: käy sisältö ja historia läpi ja kysy ennen näkyvyyden vaihtoa.
- Tyyli lukittu: Tactical Radar / Modern Cyber HUD, pohjana `drafts/hero.html`
  (paletti, fontit Space Grotesk + Inter + JetBrains Mono, taustatutka, kulmamerkit, kortit).
- Tekniikka: yksi staattinen HTML-sivu ilman buildia (ei Reactia eikä Tailwindia).
- Kieli: englanti. EMERGING / GROWING / MAINSTREAM ovat paikkamerkkejä vaiheeseen 3 asti.

## Vaihe 2 (toteutus): tila 2026-12-12
- `index.html` valmis: oikea data, FI/US-vaihto (localStorage), 3 kärkikorttia + tiivis lista, New today
  (baseline-tila), Wikipedian nousijat, lukemapaneeli, lataus-, virhe- ja tyhjätila.
- Testattu paikallisesti: molemmat maat, 360 px, injektoitu vihamielinen data. `prefers-reduced-motion`
  on CSS:ssä, mutta sitä ei ole ajettu selaimessa emuloituna.
- Statuksen paikkamerkkisääntö (vain haut): `is_new` → uusi ≥500 GROWING, muuten EMERGING; vanha ≥500
  MAINSTREAM, muuten GROWING; ei vertailukohtaa → ≥500 MAINSTREAM, ≥200 GROWING, muuten EMERGING.
- Paikallinen esikatselu: `python -m http.server` repon juuressa.
- Julkaisu: julkinen repo, GitHub Pages (main, juuri): https://niklasnordman.com/trenditutka/
- Sivun tyylin lähde on nyt `index.html` (luonnos `drafts/` ei ole repossa).

## Vaihe 3 (pisteytys): toteutettu 2026-12-12, commit odottaa kuittausta
- `collect.py` kerää `news24` (Google News RSS, katto 100) ja `days7`; `index.html` laskee statuksen niistä.
  Säännöt ja tunnetut heikkoudet: `README.md`. 8 testiä läpi.
- Koeajo väliaikaiseen kansioon: FI 5 EMERGING / 4 GROWING / 1 MAINSTREAM, US 3 / 5 / 2, ei virheitä.
- Repon `data/2026-12-12.json` on ajettu ennen muutosta, joten sivulla ei näy statuksia ennen seuraavaa keräystä.
- Pushin jälkeen: aja `collect`-workflow käsin tai odota ajoitettua ajoa (06:17 UTC) ja tarkista sivu.

## Myöhemmin
- Reddit/Hacker News -lähteet, YouTube-käyttö.
