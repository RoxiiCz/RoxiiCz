import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from update_stats import summarize, render


class StatsTests(unittest.TestCase):
    def repo(self, name, private=False, fork=False, stars=0, language="C#", owner="RoxiiCz"):
        return dict(name=name, owner={"login": owner}, private=private, fork=fork,
                    stargazers_count=stars, language=language)

    def test_public_only(self):
        repos = [
            self.repo("Example", stars=4),
            self.repo("Fork", fork=True, stars=999, language="Python"),
            self.repo("Secret", private=True, stars=999),
            self.repo("RoxiiCz", stars=999),
            self.repo("Other", owner="other", stars=999),
        ]
        stats = summarize("RoxiiCz", {"followers": 5}, repos)
        self.assertEqual(stats, {"repos": 2, "stars": 4, "followers": 5, "languages": [("C#", 1)]})

    def test_missing_visibility_excluded(self):
        data = self.repo("Unknown")
        del data["private"]
        self.assertEqual(summarize("RoxiiCz", {}, [data])["repos"], 0)

    def test_svg_valid_and_escaped(self):
        svg = render({"repos": 9, "stars": 1234, "followers": 7,
                      "languages": [("A&B", 2), ("C#", 1)]}, "2026-12-23")
        self.assertIn("A&amp;B", svg)
        self.assertIn("1,234", svg)
        ElementTree.fromstring(svg)

    def test_placeholder(self):
        svg = render()
        self.assertIn("first workflow run", svg)
        ElementTree.fromstring(svg)


if __name__ == "__main__":
    unittest.main()
