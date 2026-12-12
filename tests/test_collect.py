import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
