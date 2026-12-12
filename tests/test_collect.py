import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent.parent))
import collect

RSS = b"""<rss xmlns:ht="https://trends.google.com/trending/rss"><channel><item>
<title>politiikka</title><ht:approx_traffic>500+</ht:approx_traffic>
<ht:news_item><ht:news_item_title>Otsikko</ht:news_item_title><ht:news_item_source>Lehti</ht:news_item_source>
<ht:news_item_url>https://example.test/a</ht:news_item_url></ht:news_item>
</item></channel></rss>"""


class CollectTest(unittest.TestCase):
    def test_parse_trends(self):
        row = collect.parse_trends(RSS)[0]
        self.assertEqual((row["rank"], row["term"], row["traffic"]), (1, "politiikka", "500+"))
        self.assertEqual(row["news"][0]["source"], "Lehti")

    def test_parse_wiki_skips_system_pages_and_other_projects(self):
        rows = [("Wikipedia:Etusivu", "fi.wikipedia"), ("Toiminnot:Haku", "fi.wikipedia"),
                ("Main_Page", "en.wikipedia"), ("X", "ru.wikipedia"),
                ("Mission:_Impossible", "en.wikipedia"), ("Ossi_Ketola", "fi.wikipedia")]
        payload = {"items": [{"articles": [{"article": a, "project": p, "views_ceil": 100} for a, p in rows]}]}
        result = collect.parse_wiki(payload)
        self.assertEqual([r["title"] for r in result], ["Mission: Impossible", "Ossi Ketola"])
        self.assertEqual([r["rank"] for r in result], [1, 2])

    def test_parse_wiki_merges_same_title_across_projects(self):
        rows = [("A", "fi.wikipedia", 100), ("B", "fi.wikipedia", 150), ("A", "en.wikipedia", 100)]
        payload = {"items": [{"articles": [{"article": a, "project": p, "views_ceil": v} for a, p, v in rows]}]}
        result = collect.parse_wiki(payload)
        self.assertEqual([(r["title"], r["views"]) for r in result], [("A", 200), ("B", 150)])

    def test_mark_new(self):
        previous = {"geos": {"FI": {"trends": [{"term": "Sauna"}], "wiki": []}}}
        snapshot = {"geos": {"FI": {"trends": [{"term": "sauna"}, {"term": "lumi"}], "wiki": [{"title": "A"}]}}}
        collect.mark_new(snapshot, previous)
        self.assertEqual([r["is_new"] for r in snapshot["geos"]["FI"]["trends"]], [False, True])
        self.assertIsNone(snapshot["geos"]["FI"]["wiki"][0]["is_new"])

    def test_news_url_quotes_term_and_uses_local_edition(self):
        url = collect.news_url("FI", 'sää & "lumi"')
        self.assertIn("q=%22s%C3%A4%C3%A4+%26++lumi+%22+when%3A1d", url)
        self.assertTrue(url.endswith("&hl=fi&gl=FI&ceid=FI:fi"))
        self.assertTrue(collect.news_url("US", "x").endswith("&hl=en-US&gl=US&ceid=US:en"))

    def test_count_news(self):
        feed = lambda n: b"<rss><channel>" + b"<item/>" * n + b"</channel></rss>"
        self.assertEqual([collect.count_news(feed(n)) for n in (0, 7, 120)], [0, 7, 100])
        with self.assertRaises(ValueError):
            collect.count_news(b"<html/>")

    def test_add_news24_keeps_successful_counts_when_one_fails(self):
        trends = [{"term": "a"}, {"term": "b"}]
        responses = [b"<rss><channel><item/></channel></rss>", OSError("429")]
        with mock.patch.object(collect, "fetch", side_effect=responses):
            with self.assertRaisesRegex(RuntimeError, "1/2"):
                collect.add_news24("FI", trends)
        self.assertEqual([r["news24"] for r in trends], [1, None])

    def test_add_days7_counts_window_per_geo(self):
        def day(geo, *terms):
            return {"geos": {geo: {"trends": [{"term": t} for t in terms]}}}
        with tempfile.TemporaryDirectory() as tmp:
            for stem, value in (("2026-12-05", day("FI", "sauna")),  # ikkunan ulkopuolella
                                ("2026-12-06", day("FI", "Sauna")),
                                ("2026-12-11", day("FI", "sauna")),
                                ("2026-12-10", day("US", "lumi")),
                                ("2026-12-12", day("FI", "sauna", "lumi"))):  # saman päivän aiempi ajo
                (Path(tmp) / f"{stem}.json").write_text(json.dumps(value), encoding="utf-8")
            snapshot = day("FI", "sauna", "lumi")
            collect.add_days7(snapshot, Path(tmp), date(2026, 12, 12))
        self.assertEqual([r["days7"] for r in snapshot["geos"]["FI"]["trends"]], [3, 1])


if __name__ == "__main__":
    unittest.main()
