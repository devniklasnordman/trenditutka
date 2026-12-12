"""Kerää päivän trendit (Google Trends RSS + Wikipedian katselut) JSON-snapshotiksi."""
import json
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

GEOS = ("FI", "US")
DATA_DIR = Path(__file__).parent / "data"
USER_AGENT = "trenditutka/0.1"
TRENDS_URL = "https://trends.google.com/trending/rss?geo={geo}"
WIKI_URL = "https://wikimedia.org/api/rest_v1/metrics/pageviews/top-per-country/{geo}/all-access/{day:%Y/%m/%d}"
HT = {"ht": "https://trends.google.com/trending/rss"}
WIKI_PROJECTS = {"fi.wikipedia", "en.wikipedia"}
# Etusivut ja järjestelmäsivut eivät ole trendejä.
MAIN_PAGES = {"Main_Page", "-"}
SYSTEM_PREFIXES = (
    "Special:", "Wikipedia:", "Portal:", "File:", "Help:", "Category:", "Template:", "Talk:", "User:",
    "Toiminnot:", "Tiedosto:", "Ohje:", "Luokka:", "Malline:", "Teemasivu:", "Keskustelu:", "Käyttäjä:",
)
WIKI_LIMIT = 50


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def parse_trends(xml_bytes):
    terms = []
    for rank, item in enumerate(ET.fromstring(xml_bytes).iter("item"), start=1):
        terms.append({
            "rank": rank,
            "term": item.findtext("title", "").strip(),
            "traffic": item.findtext("ht:approx_traffic", "", HT),
            "news": [
                {
                    "title": news.findtext("ht:news_item_title", "", HT),
                    "source": news.findtext("ht:news_item_source", "", HT),
                    "url": news.findtext("ht:news_item_url", "", HT),
                }
                for news in item.findall("ht:news_item", HT)
            ],
        })
    return terms


def parse_wiki(payload):
    articles = {}  # otsikko -> rivi; sama aihe fi- ja en-Wikipediassa lasketaan yhteen
    for row in payload["items"][0]["articles"]:
        title, project = row["article"], row["project"]
        if project not in WIKI_PROJECTS or title in MAIN_PAGES or title == "Wikipedia:Etusivu":
            continue
        if title.startswith(SYSTEM_PREFIXES):
            continue
        name = title.replace("_", " ")
        entry = articles.setdefault(name, {"title": name, "project": project, "views": 0})
        entry["views"] += row["views_ceil"]
    ranked = sorted(articles.values(), key=lambda row: -row["views"])[:WIKI_LIMIT]
    return [{"rank": rank, **row} for rank, row in enumerate(ranked, start=1)]


def fetch_wiki(geo, today):
    """Wikimedian data valmistuu viiveellä, joten kokeillaan eilisestä taaksepäin."""
    for days_back in (1, 2, 3):
        day = today - timedelta(days=days_back)
        try:
            payload = json.loads(fetch(WIKI_URL.format(geo=geo, day=day)))
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            continue
        return day.isoformat(), parse_wiki(payload)
    raise RuntimeError(f"Wikipedia-dataa ei ole 3 päivän ajalta ({geo})")


def mark_new(snapshot, previous):
    """Lisää is_new-lipun. Ilman vertailukohtaa lippu on None."""
    for geo, sources in snapshot["geos"].items():
        old = (previous or {}).get("geos", {}).get(geo, {})
        for source, key in (("trends", "term"), ("wiki", "title")):
            seen = {row[key].casefold() for row in old.get(source, [])}
            for row in sources.get(source, []):
                row["is_new"] = row[key].casefold() not in seen if seen else None


def load_previous(data_dir, today):
    earlier = sorted(p for p in data_dir.glob("????-??-??.json") if p.stem < today.isoformat())
    return json.loads(earlier[-1].read_text(encoding="utf-8")) if earlier else None


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def main(data_dir=DATA_DIR):
    now = datetime.now(timezone.utc)
    today = now.date()
    snapshot = {"date": today.isoformat(), "fetched_at": now.isoformat(timespec="seconds"), "geos": {}, "errors": []}

    for geo in GEOS:
        result = snapshot["geos"][geo] = {"trends": [], "wiki": [], "wiki_date": None}
        try:
            result["trends"] = parse_trends(fetch(TRENDS_URL.format(geo=geo)))
            if not result["trends"]:
                raise RuntimeError("tyhjä syöte")
        except Exception as error:  # yksi rikki oleva lähde ei saa kaataa muita
            snapshot["errors"].append(f"trends {geo}: {error}")
        try:
            result["wiki_date"], result["wiki"] = fetch_wiki(geo, today)
        except Exception as error:
            snapshot["errors"].append(f"wiki {geo}: {error}")

    if not any(g["trends"] or g["wiki"] for g in snapshot["geos"].values()):
        print("Kaikki lähteet epäonnistuivat:", *snapshot["errors"], sep="\n", file=sys.stderr)
        return 1

    data_dir.mkdir(exist_ok=True)
    mark_new(snapshot, load_previous(data_dir, today))
    write_json(data_dir / f"{today.isoformat()}.json", snapshot)
    write_json(data_dir / "latest.json", snapshot)
    write_json(data_dir / "index.json", sorted(p.stem for p in data_dir.glob("????-??-??.json")))

    for geo, result in snapshot["geos"].items():
        print(f"{geo}: {len(result['trends'])} hakua, {len(result['wiki'])} artikkelia")
    for error in snapshot["errors"]:
        print("VIRHE:", error, file=sys.stderr)
    return 1 if snapshot["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
