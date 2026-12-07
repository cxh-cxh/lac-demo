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
    def test_timeline_has_ten_reference_frames(self):
        frames = soup.select("#select .select-ref img")
        self.assertEqual(len(frames), 10)
        self.assertTrue(all(img.has_attr("alt") for img in frames))
        self.assertEqual(soup.select("#select .select-ref figcaption"), [])
        self.assertIsNone(soup.select_one(".select-axis-range"))

    def test_ten_query_rows(self):
        rows = soup.select("#select .select-row")
        self.assertEqual(len(rows), 10)
        self.assertEqual([r.get("data-query") for r in rows],
                         ["t0 · step 0", "t2 · step 60", "t4 · step 120", "t6 · step 180",
                          "t8 · step 240", "t10 · step 300", "t12 · step 360", "t14 · step 420",
                          "t16 · step 480", "t18 · step 540"])
        self.assertEqual([r.get("data-start-frame") for r in rows],
                         ["6", "57", "81", "82", "103", "130", "150", "177", "194", "219"])
        self.assertEqual([r.get("data-end-frame") for r in rows],
                         ["34", "72", "90", "91", "118", "139", "159", "186", "203", "233"])
        for row in rows:
            for attr in ("data-obs", "data-start-img", "data-end-img"):
                self.assertTrue(row.get(attr).startswith("assets/img/select_"))

    def test_one_row_selected_and_detail_matches(self):
        rows = soup.select("#select .select-row")
        selected = [r for r in rows if r.get("aria-pressed") == "true"]
        self.assertEqual(len(selected), 1)
        self.assertIs(selected[0], rows[0])
        self.assertEqual(soup.select_one("#select-start-label").get_text(strip=True), "f6")
        self.assertEqual(soup.select_one("#select-end-label").get_text(strip=True), "f34")
        self.assertEqual(soup.select_one("#select-query-label").get_text(strip=True), "t0 · step 0")
        self.assertEqual(soup.select_one("#select-start")["src"], rows[0]["data-start-img"])
        self.assertEqual(soup.select_one("#select-end")["src"], rows[0]["data-end-img"])

    def test_locator_flow(self):
        nodes = [n.get_text(strip=True) for n in soup.select("#select .select-flow .flow-node")]
        self.assertEqual(nodes, ["Current observation", "DINO", "Locator", "Start / end"])

    def test_select_copy_and_removed_animation(self):
        text = soup.select_one("#select").get_text(" ", strip=True)
        self.assertIn("re-localized each time", text)
        self.assertIn("Start and end are frame indices", text)
        self.assertEqual(soup.select("#select .bracket"), [])
        self.assertEqual(soup.select("#select .timeline"), [])
        self.assertEqual(soup.select("#select .obs-stack"), [])


class TestExtract(unittest.TestCase):
    def test_endpoints_and_latent(self):
        imgs = soup.select("#extract img")
        self.assertGreaterEqual(len(imgs), 4)
        text = soup.select_one("#extract").get_text(" ", strip=True)
        for token in ("ŝ", "ê", "LAM Encoder", "z_r"):
            self.assertIn(token, text)
        self.assertEqual(soup.select("#extract .chip"), [])

    def test_flow_order_and_stage_labels(self):
        nodes = [n.find(string=True, recursive=False).strip() for n in soup.select("#extract .flow-node")]
        self.assertEqual(nodes, ["DINO", "LAM Encoder"])
        labels = [l.get_text(strip=True) for l in soup.select("#extract .stage-label")]
        self.assertEqual(labels, ["Start / end", "DINO features"])
        self.assertEqual(len(soup.select('#extract .frozen-mark[aria-label="Frozen"]')), 2)
        extract_text = soup.select_one("#extract").get_text(" ", strip=True).lower()
        self.assertNotIn("attention", extract_text)
        self.assertEqual(soup.select("#extract .stage-note"), [])


class TestAdapt(unittest.TestCase):
    def test_all_nodes_present(self):
        text = soup.select_one("#adapt").get_text(" ", strip=True)
        for label in ("Observation + Instruction", "VLM Encoder", "z_b", "z_r",
                      "Contextualize", "z_d", "Subgoal", "Action Head", "A_t"):
            self.assertIn(label, text)

    def test_contextualize_has_both_inputs(self):
        row = soup.select_one("#adapt .arch-context-row")
        self.assertIsNotNone(row)
        self.assertEqual(row.select_one(".arch-side-input .arch-capsule").get_text(strip=True), "z_r")
        self.assertEqual(row.select_one(".arch-side-arrow").get_text(strip=True), "→")
        self.assertEqual(row.select_one(".arch-node--context").get_text(strip=True), "Contextualize")
        labels = [n.get_text(" ", strip=True) for n in soup.select(
            "#adapt .arch-capsule, #adapt .arch-node--context")]
        self.assertLess(labels.index("z_b"), labels.index("Contextualize"))
        self.assertLess(labels.index("z_r"), labels.index("Contextualize"))

    def test_subgoal_note_and_join_removed(self):
        text = soup.select_one("#adapt").get_text(" ", strip=True)
        self.assertNotIn("nearest-neighbor visualization", text)
        self.assertNotIn("z_b + Subgoal", text)
        self.assertEqual(soup.select("#adapt .arch-node-note"), [])
        self.assertEqual(soup.select("#adapt .arch-join"), [])
        self.assertEqual(soup.select("#adapt .chip"), [])


class TestVideos(unittest.TestCase):
    def test_follow_has_six_videos(self):
        vids = soup.select("#follow video")
        self.assertEqual(len(vids), 6)
        self.assertEqual({v["data-slot"] for v in vids},
                         {"a-human", "a-lac", "a-zero", "b-human", "b-lac", "b-zero"})

    def test_gallery_has_two_players(self):
        vids = soup.select("#results video")
        self.assertEqual([v.get("id") for v in vids], ["gallery-human", "gallery-robot"])
        for video in vids:
            self.assertEqual(video.get("preload"), "none")
            self.assertTrue(video.has_attr("muted"))
            self.assertTrue(video.has_attr("playsinline"))
            self.assertTrue(video.get("poster"))

    def test_posters_are_deferred(self):
        deferred = soup.select("video[data-poster]")
        self.assertEqual(len(deferred), 6)  # FOLLOW clips
        self.assertTrue(all(p["data-poster"].startswith("assets/img/poster_") for p in deferred))
        self.assertEqual(len(soup.select("video[poster]")), 3)  # hero + gallery pair

    def test_below_fold_images_are_lazy(self):
        imgs = soup.select("img")
        self.assertEqual(len(imgs), 29)  # SELECT 23 + diagrams/frames 6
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

    def test_task_options_carry_all_variants(self):
        tasks = soup.select(".gallery-option[data-task]")
        self.assertEqual(len(tasks), 16)
        for task in tasks:
            is_real = task.get("data-real") == "true"
            for method in ("human", "lac", "zero"):
                video = task["data-video-" + method]
                poster = task["data-poster-" + method]
                if is_real:
                    self.assertFalse(video.startswith("assets/video/ph_"))
                    self.assertFalse(poster.startswith("assets/img/ph_"))
                else:
                    self.assertTrue(video.startswith("assets/video/ph_"))
                    self.assertTrue(poster.startswith("assets/img/ph_"))
        methods = [m.get_text(strip=True) for m in soup.select(".gallery-option[data-method]")]
        self.assertEqual(methods, ["LAC", "Zero-WAM"] * 4)

    def test_standard_uses_real_media(self):
        tasks = soup.select("#panel-standard .gallery-option[data-task]")
        self.assertEqual(len(tasks), 4)
        for task in tasks:
            self.assertEqual(task.get("data-real"), "true")
            self.assertEqual(
                [task["data-video-" + m] for m in ("human", "lac", "zero")],
                [f"assets/video/standard_{task['data-task']}_{m}.mp4" for m in ("human", "lac", "zero")],
            )
        self.assertEqual(soup.select("#panel-standard .gallery-option[data-task]:not([data-real])"), [])
        self.assertTrue(soup.select_one("#gallery-badge").has_attr("hidden"))
        self.assertTrue(soup.select_one("#gallery-honesty").has_attr("hidden"))
        self.assertTrue(soup.select_one("#gallery-fine-print").has_attr("hidden"))

    def test_task_order(self):
        labels = [t.get_text(strip=True) for t in
                  soup.select("#panel-standard .gallery-option[data-task]")]
        self.assertEqual(labels, ["Tray arrangement", "Tower building",
                                  "Drawer storage", "Tube transfer"])
        for panel in soup.select("#panel-unseen-object, #panel-unseen-background"):
            self.assertEqual([t.get_text(strip=True) for t in panel.select(".gallery-option[data-task]")],
                             labels)

    def test_one_selection_per_row(self):
        for panel in soup.select('[role="tabpanel"]'):
            self.assertEqual(len(panel.select('.gallery-option[data-method][aria-pressed="true"]')), 1)
            self.assertEqual(len(panel.select('.gallery-option[data-task][aria-pressed="true"]')), 1)

    def test_players_match_first_task(self):
        first = soup.select_one('.gallery-panel:not([hidden]) .gallery-option[data-task][aria-pressed="true"]')
        self.assertEqual(first.get_text(strip=True), "Tray arrangement")
        human = soup.select_one("#gallery-human")
        robot = soup.select_one("#gallery-robot")
        self.assertEqual(human.get("src"), first["data-video-human"])
        self.assertEqual(human.get("poster"), first["data-poster-human"])
        self.assertEqual(robot.get("src"), first["data-video-lac"])
        self.assertEqual(robot.get("poster"), first["data-poster-lac"])
        self.assertIsNotNone(human.parent.select_one(".video-toggle"))
        self.assertIsNotNone(robot.parent.select_one(".video-toggle"))
        self.assertEqual(soup.select_one("#gallery-human-caption").get_text(strip=True), "Human")
        self.assertEqual(soup.select_one("#gallery-robot-caption").get_text(strip=True), "LAC")

    def test_placeholder_copy(self):
        text = soup.select_one("#results").get_text(" ", strip=True)
        self.assertIn("Real-robot experiments.", text)
        self.assertIn("Standard shows real robot rollouts; the other three groups remain placeholders", text)
        self.assertIn("Placeholder slates are not experimental results.", text)
        note = soup.select_one("#gallery-note")
        self.assertEqual(note.get_text(strip=True),
                         "Four seen tasks with the original objects and tabletop. Robot clips play at 2× speed.")
        self.assertLess(note.sourceline, soup.select_one(".gallery-stage").sourceline)
        notes = {p["id"]: p.get("data-group-note") for p in soup.select('[role="tabpanel"]')}
        self.assertEqual(notes, {
            "panel-standard": "Four seen tasks with the original objects and tabletop. Robot clips play at 2× speed.",
            "panel-unseen-object": "Held-out object instances for the same four tasks.",
            "panel-unseen-background": "Same tasks and objects, with the tablecloth replaced.",
            "panel-new-task": "Tasks held out from post-training.",
        })

    def test_old_result_cards_removed(self):
        self.assertEqual(soup.select(".task-card"), [])
        self.assertEqual(soup.select(".badge"), [])
        text = soup.get_text(" ", strip=True)
        for token in ("+17.5%", "33.4s", "40 rollouts per task"):
            self.assertNotIn(token, text)


class TestParts(unittest.TestCase):
    def test_two_parts(self):
        parts = soup.select("main > section.part")
        self.assertEqual([p["id"] for p in parts], ["method", "results-part"])
        self.assertEqual([p.select_one(".part-title").get_text(strip=True) for p in parts],
                         ["Method", "Results"])
        self.assertEqual([p.select_one(".part-head .kicker").get_text(strip=True) for p in parts],
                         ["Part 01", "Part 02"])

    def test_part_index(self):
        self.assertEqual([a["href"] for a in soup.select("#method .part-index a")],
                         ["#select", "#extract", "#adapt"])
        self.assertEqual([a["href"] for a in soup.select("#results-part .part-index a")],
                         ["#follow", "#results"])

    def test_sections_are_nested(self):
        for section_id in ("select", "extract", "adapt"):
            self.assertIsNotNone(soup.select_one(f"#method #{section_id}"))
        for section_id in ("follow", "results"):
            self.assertIsNotNone(soup.select_one(f"#results-part #{section_id}"))

    def test_subsection_kickers(self):
        kickers = [p.get_text(strip=True) for p in soup.select(
            "main > .part .section > .wrap > .kicker")]
        self.assertEqual(kickers, ["01 · SELECT", "02 · EXTRACT", "03 · ADAPT",
                                   "01 · FOLLOW", "02 · EXPERIMENTS"])

    def test_top_nav_sections(self):
        self.assertEqual([a["href"] for a in soup.select(".section-nav a")],
                         ["#method", "#results-part"])


class TestRailAndClosing(unittest.TestCase):
    def test_rail_links(self):
        hrefs = [a["href"] for a in soup.select("#progress-rail a")]
        self.assertEqual(hrefs, ["#method", "#results-part"])

    def test_rail_links_have_names(self):
        labels = [a.get("aria-label") for a in soup.select("#progress-rail a")]
        self.assertEqual(labels, ["Method", "Results"])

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
