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


class TestSelect(unittest.TestCase):
    def test_timeline_has_ten_frames(self):
        self.assertEqual(len(soup.select("#select img.ref-frame")), 10)
        self.assertTrue(all(img.has_attr("alt") for img in soup.select("#select img.ref-frame")))

    def test_select_copy_and_assets(self):
        text = soup.select_one("#select").get_text(" ", strip=True)
        self.assertIn("re-localized from every new frame", text.lower())
        for name in ("observation.png", "attention_current.png"):
            self.assertIn(name, str(soup.select_one("#select")))


class TestExtract(unittest.TestCase):
    def test_endpoints_and_latent(self):
        imgs = soup.select("#extract img")
        self.assertGreaterEqual(len(imgs), 4)
        text = soup.select_one("#extract").get_text(" ", strip=True)
        for token in ("ŝ", "ê", "LAM Encoder", "z_r", "no action labels"):
            self.assertIn(token, text)


class TestAdapt(unittest.TestCase):
    def test_all_nodes_present(self):
        text = soup.select_one("#adapt").get_text(" ", strip=True)
        for label in ("Observation + Instruction", "VLM Encoder", "z_b", "z_r",
                      "Contextualize", "z_d", "Subgoal", "Action Head", "A_t"):
            self.assertIn(label, text)

    def test_subgoal_is_labelled_as_visualization(self):
        text = soup.select_one("#adapt").get_text(" ", strip=True).lower()
        self.assertIn("nearest-neighbor visualization", text)
