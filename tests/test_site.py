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
        links = soup.select("[data-link]")
        self.assertEqual(len(links), 6)  # nav, hero, closing
        for link in links:
            self.assertTrue(link.has_attr("hidden"))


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
            self.assertTrue(v.get("poster") or v.get("data-poster"))
            self.assertEqual(v.get("preload"), "none")
            self.assertTrue(v.has_attr("muted"))
            self.assertTrue(v.has_attr("playsinline"))

    def test_numbers_belong_to_their_task(self):
        expected = {
            "Tray arrangement": ("+17.5%", "1.0 · 33.4s", "1.0 · 64.4s"),
            "Drawer storage": ("+43.4%", "1.0 · 44.0s", "0.0 · 59.6s"),
            "Tower building": ("+43.8%", "0.875 · 88.0s", "0.625 · 176.0s"),
            "Tube transfer": ("+27.5%", "1.0 · 25.7s", "1.0 · 50.7s"),
        }
        cards = {c.select_one("h3").get_text(strip=True): c for c in soup.select("#results .task-card")}
        self.assertEqual(set(cards), set(expected))
        for title, (badge, lac, zero) in expected.items():
            card = cards[title]
            self.assertEqual(card.select_one(".badge").get_text(strip=True), badge)
            stats = [s.get_text(strip=True) for s in card.select(".stat")]
            self.assertEqual(stats, [lac, zero], title)
            methods = [m.get_text(strip=True) for m in card.select(".method")]
            self.assertEqual(methods, ["LAC", "Zero-WAM"], title)

    def test_copy(self):
        text = soup.select_one("#results").get_text(" ", strip=True)
        for token in ("40 rollouts per task", "representative rollouts"):
            self.assertIn(token, text)

    def test_posters_are_deferred(self):
        deferred = soup.select("video[data-poster]")
        self.assertEqual(len(deferred), 14)
        self.assertTrue(all(p["data-poster"].startswith("assets/img/poster_") for p in deferred))
        self.assertEqual(len(soup.select("video[poster]")), 1)  # hero only

    def test_below_fold_images_are_lazy(self):
        imgs = soup.select("img")
        self.assertEqual(len(imgs), 18)
        for img in imgs:
            self.assertEqual(img.get("loading"), "lazy")

    def test_every_video_has_a_toggle(self):
        for v in soup.select("video"):
            self.assertIsNotNone(v.parent.select_one("button.video-toggle"))


class TestRailAndClosing(unittest.TestCase):
    def test_rail_links(self):
        hrefs = [a["href"] for a in soup.select("#progress-rail a")]
        self.assertEqual(hrefs, ["#select", "#extract", "#adapt", "#follow", "#results"])

    def test_rail_links_have_names(self):
        labels = [a.get("aria-label") for a in soup.select("#progress-rail a")]
        self.assertEqual(labels, ["Select", "Extract", "Adapt", "Follow", "Results"])

    def test_follow_copy(self):
        follow = soup.select_one("#follow")
        self.assertIn("Two instructions, two human references", follow.get_text(" ", strip=True))
        overlays = [o.get_text(strip=True) for o in follow.select(".overlay--fail")]
        self.assertEqual(overlays, ["Fails to grasp the correct tube", "Tries to grasp the wrong tube"])

    def test_closing_copy(self):
        text = soup.select_one("#closing").get_text(" ", strip=True)
        self.assertIn("One video. No action labels. No fine-tuning.", text)

    def test_reduced_motion_css(self):
        css = (ROOT / "assets/css/style.css").read_text(encoding="utf8")
        self.assertIn("prefers-reduced-motion", css)


class TestBehaviourSource(unittest.TestCase):
    """Static guards for the two behaviours a DOM-less suite can still inspect."""

    def setUp(self):
        self.js = (ROOT / "assets/js/main.js").read_text(encoding="utf8")

    def test_rail_clears_current(self):
        self.assertIn("link.removeAttribute(\"aria-current\")", self.js)
        self.assertIn("current = null", self.js)

    def test_toggle_keeps_specific_labels(self):
        self.assertIn('pauseLabel.replace(/^Pause/, "Play")', self.js)
        self.assertNotIn('video.paused ? "Play video"', self.js)
