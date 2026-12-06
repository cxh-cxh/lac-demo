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
        self.assertEqual(len(links), 4)  # nav + hero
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

    def test_gallery_has_one_player(self):
        vids = soup.select("#results video")
        self.assertEqual(len(vids), 1)
        video = vids[0]
        self.assertEqual(video.get("id"), "gallery-video")
        self.assertEqual(video.get("preload"), "none")
        self.assertTrue(video.has_attr("muted"))
        self.assertTrue(video.has_attr("playsinline"))
        self.assertTrue(video.get("poster"))

    def test_posters_are_deferred(self):
        deferred = soup.select("video[data-poster]")
        self.assertEqual(len(deferred), 6)  # FOLLOW clips
        self.assertTrue(all(p["data-poster"].startswith("assets/img/poster_") for p in deferred))
        self.assertEqual(len(soup.select("video[poster]")), 2)  # hero + gallery player

    def test_below_fold_images_are_lazy(self):
        imgs = soup.select("img")
        self.assertEqual(len(imgs), 18)  # diagrams and reference frames
        for img in imgs:
            self.assertEqual(img.get("loading"), "lazy")

    def test_every_video_has_a_toggle(self):
        for v in soup.select("video"):
            self.assertIsNotNone(v.parent.select_one("button.video-toggle"))


class TestGallery(unittest.TestCase):
    def test_tabs(self):
        tabs = soup.select('[role="tab"]')
        self.assertEqual([t.get_text(strip=True) for t in tabs],
                         ["Standard", "Unseen objects", "Unseen backgrounds", "New tasks"])
        self.assertEqual([t.get("aria-selected") for t in tabs],
                         ["true", "false", "false", "false"])
        self.assertEqual(soup.select_one(".gallery-label").get_text(strip=True), "Experiment")

    def test_panels(self):
        panels = soup.select('[role="tabpanel"]')
        self.assertEqual([p.get("id") for p in panels],
                         ["panel-standard", "panel-unseen-object",
                          "panel-unseen-background", "panel-new-task"])
        self.assertFalse(panels[0].has_attr("hidden"))
        for panel in panels[1:]:
            self.assertTrue(panel.has_attr("hidden"))

    def test_two_option_rows_per_group(self):
        panels = soup.select('[role="tabpanel"]')
        for panel in panels:
            self.assertEqual(len(panel.select(".gallery-option[data-method]")), 2, panel.get("id"))
            self.assertEqual(len(panel.select(".gallery-option[data-task]")), 4, panel.get("id"))
            labels = [l.get_text(strip=True) for l in panel.select(".control-label")]
            self.assertEqual(labels, ["Model", "Task"])

    def test_task_options_carry_all_four_variants(self):
        tasks = soup.select(".gallery-option[data-task]")
        self.assertEqual(len(tasks), 16)
        for task in tasks:
            for method in ("lac", "zero"):
                self.assertTrue(task["data-video-" + method].startswith("assets/video/ph_"))
                self.assertTrue(task["data-poster-" + method].startswith("assets/img/ph_"))
        methods = [m.get_text(strip=True) for m in soup.select(".gallery-option[data-method]")]
        self.assertEqual(methods, ["LAC", "Zero-WAM"] * 4)

    def test_one_selection_per_row(self):
        for panel in soup.select('[role="tabpanel"]'):
            self.assertEqual(len(panel.select('.gallery-option[data-method][aria-pressed="true"]')), 1)
            self.assertEqual(len(panel.select('.gallery-option[data-task][aria-pressed="true"]')), 1)

    def test_player_matches_first_task(self):
        first = soup.select_one('.gallery-panel:not([hidden]) .gallery-option[data-task][aria-pressed="true"]')
        video = soup.select_one("#gallery-video")
        self.assertEqual(video.get("src"), first["data-video-lac"])
        self.assertEqual(video.get("poster"), first["data-poster-lac"])
        self.assertIsNotNone(soup.select_one("#gallery-toggle"))

    def test_placeholder_copy(self):
        text = soup.select_one("#results").get_text(" ", strip=True)
        self.assertIn("Real-robot experiments.", text)
        self.assertIn("Placeholder slates are not experimental results.", text)
        for note in ("Four seen tasks with the original objects and tabletop.",
                     "Held-out object instances for the same four tasks.",
                     "Same tasks and objects, with the tablecloth replaced.",
                     "Tasks held out from post-training."):
            self.assertIn(note, text)

    def test_old_result_cards_removed(self):
        self.assertEqual(soup.select(".task-card"), [])
        self.assertEqual(soup.select(".badge"), [])
        text = soup.get_text(" ", strip=True)
        for token in ("+17.5%", "33.4s", "40 rollouts per task"):
            self.assertNotIn(token, text)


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

    def test_closing_statement_removed(self):
        self.assertEqual(soup.select("#closing"), [])
        text = soup.get_text(" ", strip=True)
        self.assertNotIn("In one sentence", text)
        self.assertNotIn("One video. No action labels. No fine-tuning.", text)
        footer = soup.select_one("footer.site-footer")
        self.assertIsNotNone(footer)
        self.assertIn("Contextualizing Latent Actions", footer.get_text(" ", strip=True))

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
