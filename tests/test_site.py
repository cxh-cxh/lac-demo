import unittest
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
soup = BeautifulSoup((ROOT / "index.html").read_text(encoding="utf8"), "html.parser")


class TestHero(unittest.TestCase):
    def test_title_and_lede(self):
        self.assertEqual(
            soup.select_one("h1").get_text(" ", strip=True),
            "Contextualizing Latent Actions for In-Context Robot Manipulation",
        )
        self.assertIn("One human video is enough", soup.select_one(".hero .lede").get_text())

    def test_three_questions(self):
        cards = soup.select(".question-card")
        self.assertEqual(len(cards), 3)
        self.assertEqual([c.select_one(".num").get_text(strip=True) for c in cards], ["01", "02", "03"])
        self.assertEqual([c.select_one(".name").get_text(strip=True) for c in cards], ["SELECT", "EXTRACT", "ADAPT"])

    def test_links_hidden(self):
        for key in ("paper", "code"):
            self.assertTrue(soup.select_one(f'[data-link="{key}"]').has_attr("hidden"))
