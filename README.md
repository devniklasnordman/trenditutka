# Trenditutka

Päivittäinen snapshot siitä, mikä Suomessa ja Yhdysvalloissa nousee: Google Trendsin haut ja Wikipedian luetuimmat artikkelit.

```powershell
python collect.py
```

```powershell
python -m unittest discover -s tests
```

Vain Pythonin standardikirjasto, ei riippuvuuksia. GitHub Actions ajaa keräyksen päivittäin.

## Data

| Tiedosto | Sisältö |
|---|---|
| `data/YYYY-MM-DD.json` | Päivän snapshot (ajopäivä UTC) |
| `data/latest.json` | Viimeisin snapshot |
| `data/index.json` | Saatavilla olevat päivät |

- `geos.<FI\|US>.trends`: `rank`, `term`, `traffic`, `news`, `is_new`
- `geos.<FI\|US>.wiki`: `rank`, `title`, `project`, `views`, `is_new`
- `wiki_date`: päivä, jolta katselut ovat (yleensä eilinen)
- `is_new`: ei esiintynyt edellisessä snapshotissa (`null`, jos vertailukohtaa ei ole)
- `errors`: epäonnistuneet lähteet
