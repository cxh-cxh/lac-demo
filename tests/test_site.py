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


class TestVideos(unittest.TestCase):
    def test_follow_has_six_videos(self):
        vids = soup.select("#follow video")
        self.assertEqual(len(vids), 6)
        self.assertEqual({v["data-slot"] for v in vids},
                         {"a-human", "a-lac", "a-zero", "b-human", "b-lac", "b-zero"})

    def test_results_has_eight_videos(self):
        self.assertEqual(len(soup.select("#results video")), 8)
        for v in soup.select("#results video"):
            self.assertTrue(v.has_attr("poster"))
            self.assertEqual(v.get("preload"), "none")
            self.assertTrue(v.has_attr("muted"))
            self.assertTrue(v.has_attr("playsinline"))

    def test_copy_and_numbers(self):
        text = soup.select_one("#results").get_text(" ", strip=True)
        for token in ("1.0", "33.4s", "64.4s", "+17.5%", "0.875", "176.0s", "+27.5%",
                      "40 rollouts per task", "representative rollouts"):
            self.assertIn(token, text)

    def test_every_video_has_a_toggle(self):
        for v in soup.select("video"):
            self.assertIsNotNone(v.parent.select_one("button.video-toggle"))


class TestRailAndClosing(unittest.TestCase):
    def test_rail_links(self):
        hrefs = [a["href"] for a in soup.select("#progress-rail a")]
        self.assertEqual(hrefs, ["#select", "#extract", "#adapt", "#follow", "#results"])

    def test_closing_copy(self):
        text = soup.select_one("#closing").get_text(" ", strip=True)
        self.assertIn("One video. No action labels. No fine-tuning.", text)

    def test_reduced_motion_css(self):
        css = (ROOT / "assets/css/style.css").read_text(encoding="utf8")
        self.assertIn("prefers-reduced-motion", css)
