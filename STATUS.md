# Tila

## Valmis (vaihe 1)
- `collect.py`: Google Trends RSS + Wikipedian katselut, FI + US, testit `tests/`-kansiossa
- `.github/workflows/collect.yml`: päivittäinen ajo
- Ensimmäinen snapshot `data/`-kansiossa

## Seuraavaksi (vaihe 2: visualisointi)
- Visuaalisesti näyttävä näkymä: FI/US-vaihto, top-haut, Wikipedian nousijat, "uusi tänään"
- Päätä ensin julkaisutapa. Artifact ei todennäköisesti voi hakea dataa GitHubista (CSP),
  joten vaihtoehdot: GitHub Pages (ilmaiseksi vain julkisesta repositoriosta),
  niklasnordman.com tai artifact, johon data upotetaan julkaisuhetkellä.
- Kerää design-referenssit (2–3) ennen ensimmäistä luonnosta.

## Myöhemmin (vaihe 3)
- Pisteytys viikon datan jälkeen. Uutisten määrä kylläisyyssignaalina (`news` on jo datassa).
- Reddit/Hacker News -lähteet, YouTube-käyttö.
