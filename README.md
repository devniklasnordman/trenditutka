# Trenditutka

Päivittäinen snapshot siitä, mikä Suomessa ja Yhdysvalloissa nousee: Google Trendsin haut, niiden uutismäärä Google Newsissa ja Wikipedian luetuimmat artikkelit.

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

- `geos.<FI\|US>.trends`: `rank`, `term`, `traffic`, `news`, `is_new`, `news24`, `days7`
- `geos.<FI\|US>.wiki`: `rank`, `title`, `project`, `views`, `is_new`
- `wiki_date`: päivä, jolta katselut ovat (yleensä eilinen)
- `is_new`: ei esiintynyt edellisessä snapshotissa (`null`, jos vertailukohtaa ei ole)
- `news24`: Google News RSS -osumat haulle `"termi" when:1d` maan kielellä ja alueella, katto 100 (`null`, jos haku epäonnistui)
- `days7`: monenako päivänä viimeisistä seitsemästä (tämä mukaan lukien) haku on ollut listalla
- `errors`: epäonnistuneet lähteet

## Status

Sivu laskee hakujen statuksen näistä kahdesta kentästä. `traffic` ei vaikuta.

| `news24` | Status |
|---|---|
| alle 10 | EMERGING |
| 10–49 | GROWING |
| vähintään 50 | MAINSTREAM |

Jos `days7` on vähintään 3, status nousee yhden askeleen. Ilman `news24`-arvoa statusta ei näytetä.

Tunnetut heikkoudet: englanninkieliset haut jäävät Suomessa alakanttiin, ja lehden niminen haku (esim. kaleva) saa liian suuren määrän.
