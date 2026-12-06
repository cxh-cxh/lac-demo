# LAC Demo Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local, static, single-page scroll narrative that presents the 7-slide LAC demo deck with its real robot videos and rebuilt diagrams.

**Architecture:** Plain HTML/CSS/JS served from the repo root. A Python asset pipeline extracts and transcodes the 14 clips and their posters from the source PPTX into `assets/`. No framework, no build step, no external requests. Deployment is intentionally out of scope for now; the site runs with `python -m http.server`.

**Tech Stack:** HTML5, CSS3, vanilla JS (IntersectionObserver), Python 3.12 (`zipfile`, `Pillow`, `imageio_ffmpeg`), `unittest`, BeautifulSoup for test assertions.

**Spec:** `docs/superpowers/specs/2026-12-02-lac-demo-site-design.md`

## Global Constraints

- English UI copy; Chinese comments/docs allowed.
- Local only: do not create a remote repo, do not enable GitHub Pages, do not publish assets.
- All numbers come from `LAC_demo_slides_1127.pptx`; do not recompute or “fix” them.
- Palette: bg `#FBFAF8`, card `#FFFFFF`, ink `#0F172A`, muted `#64748B`, hairline `#E7E5E4`, reference `#B45309`, robot `#1D4ED8`, success `#047857`, failure `#B91C1C`.
- Font stack: `Inter, "Helvetica Neue", Arial, "Noto Sans SC", system-ui, sans-serif`; no web fonts.
- Max content width `1180px`; breakpoints at `1024px`, `768px`, `560px`.
- No JS framework, no build tool, no CDN, no analytics.
- Video: muted, playsinline, loop, `preload="none"`, poster, no audio track; per clip ≤ 3.5MB; all video ≤ 25MB.
- First screen (HTML+CSS+JS+hero poster) ≤ 300KB before video.
- Every video has a focusable play/pause control; honour `prefers-reduced-motion`.
- Hero authors omitted; `Paper`/`Code` links stay hidden until URLs are supplied.
- 14 clips exactly, mapped as in the spec §8.
- Local preview: `python -m http.server 8000`.

## Review Focus

- **Autoplay blocked** — a visitor scrolls to FOLLOW and sees posters only. Every video must be `muted playsinline` and carry a visible toggle; after scrolling into view, `video.paused` must be `false` (Task 5).
- **Case-sensitive 404s** — GitHub Pages/Linux treat `Assets/Video` and `assets/video` differently. Every local `src`/`href` must resolve on disk (Task 7).
- **390px overflow** — the 3-column comparison and 4-node architecture diagram can force horizontal scroll. `document.documentElement.scrollWidth <= window.innerWidth` at 390px (Task 6).
- **Reduced motion** — with `prefers-reduced-motion: reduce`, no autoplay and no reveal transforms; controls still work (Task 6).
- **Layout shift on slow connections** — videos must reserve space via `aspect-ratio` and show a poster before bytes arrive (Task 5).

---

### Task 1: Project scaffold and asset pipeline

**Files:**
- Create: `scripts/build_assets.py`
- Create: `tests/test_build_assets.py`
- Create: `.gitignore`
- Outputs: `assets/video/*.mp4`, `assets/img/*`, `assets/manifest.json`

**Interfaces:**
- Produces: `VIDEO_MAP: dict[str, str]` (media filename stem → semantic stem), `IMAGE_MAP`, `POSTER_MAP`, `transcode(src: Path, dst: Path, crf: int = 27, duration: float | None = None) -> Path`, `probe_duration(path: Path) -> float`, `build(pptx: Path, out: Path) -> dict`.
- Produces on disk: `assets/video/<semantic>.mp4` for all 14 stems, `assets/img/ref_frame_01..10.jpg`, `observation.png`, `attention_current.png`, `attention_start.png`, `attention_end.png`, `subgoal.png`, `poster_<semantic>.jpg`, and `assets/manifest.json`.

- [ ] **Step 1: Initialise the repo and dev scaffolding**

```bash
cd C:\Users\cxh17\Documents\Research\lac-demo
git init
python -m pip install --quiet beautifulsoup4 pillow imageio-ffmpeg
```

`.gitignore`:

```
__pycache__/
*.pyc
.pytest_cache/
```

- [ ] **Step 2: Write the failing mapping test**

`tests/test_build_assets.py`:

```python
import unittest
from scripts.build_assets import VIDEO_MAP, IMAGE_MAP, POSTER_MAP

class TestMapping(unittest.TestCase):
    def test_fourteen_unique_clips(self):
        self.assertEqual(len(VIDEO_MAP), 14)
        self.assertEqual(len(set(VIDEO_MAP.values())), 14)

    def test_known_mappings(self):
        self.assertEqual(VIDEO_MAP["media10"], "tube_lac")
        self.assertEqual(VIDEO_MAP["media13"], "tower_zero")
        self.assertEqual(VIDEO_MAP["media5"], "follow_a_human")
        self.assertEqual(IMAGE_MAP["image10.jpg"], "ref_frame_01.jpg")
        self.assertEqual(IMAGE_MAP["image1.jpg"], "ref_frame_10.jpg")
        self.assertEqual(POSTER_MAP["image32.png"], "poster_tower_zero.jpg")
```

- [ ] **Step 3: Run the test to verify it fails**

Run: `python -m unittest tests.test_build_assets -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts.build_assets'` or missing names.

- [ ] **Step 4: Implement the mapping constants and transcode helper**

In `scripts/build_assets.py` define the three dicts exactly:

```python
VIDEO_MAP = {
    "media5": "follow_a_human", "media3": "follow_a_lac", "media4": "follow_a_zero",
    "media6": "follow_b_human", "media2": "follow_b_lac", "media1": "follow_b_zero",
    "media8": "tray_lac", "media12": "tray_zero",
    "media9": "drawer_lac", "media7": "drawer_zero",
    "media11": "tower_lac", "media13": "tower_zero",
    "media10": "tube_lac", "media14": "tube_zero",
}

IMAGE_MAP = {
    "image10.jpg": "ref_frame_01.jpg", "image9.jpg": "ref_frame_02.jpg",
    "image8.jpg": "ref_frame_03.jpg", "image7.jpg": "ref_frame_04.jpg",
    "image6.jpg": "ref_frame_05.jpg", "image5.jpg": "ref_frame_06.jpg",
    "image4.jpg": "ref_frame_07.jpg", "image3.jpg": "ref_frame_08.jpg",
    "image2.jpg": "ref_frame_09.jpg", "image1.jpg": "ref_frame_10.jpg",
    "image11.png": "observation.png", "image12.png": "attention_current.png",
    "image13.png": "attention_start.png", "image14.png": "attention_end.png",
    "image18.png": "subgoal.png",
}

POSTER_MAP = {
    "image24.png": "poster_follow_a_human.jpg", "image22.png": "poster_follow_a_lac.jpg",
    "image23.png": "poster_follow_a_zero.jpg", "image25.png": "poster_follow_b_human.jpg",
    "image21.png": "poster_follow_b_lac.jpg", "image20.png": "poster_follow_b_zero.jpg",
    "image27.png": "poster_tray_lac.jpg", "image31.png": "poster_tray_zero.jpg",
    "image28.png": "poster_drawer_lac.jpg", "image26.png": "poster_drawer_zero.jpg",
    "image30.png": "poster_tower_lac.jpg", "image32.png": "poster_tower_zero.jpg",
    "image29.png": "poster_tube_lac.jpg", "image33.png": "poster_tube_zero.jpg",
}
```

`transcode` uses `imageio_ffmpeg.get_ffmpeg_exe()` and this argument list, appending `["-t", str(duration)]` when `duration` is not None:

```python
[ff, "-y", "-i", str(src),
 "-vf", r"scale=min(1280\,iw):-2",
 "-c:v", "libx264", "-crf", str(crf), "-preset", "slow",
 "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(dst)]
```

- [ ] **Step 5: Run the mapping test to verify it passes**

Run: `python -m unittest tests.test_build_assets -v`
Expected: PASS (2 tests).

- [ ] **Step 6: Write the failing transcode test**

Add to `tests/test_build_assets.py`:

```python
import tempfile, zipfile
from pathlib import Path
from scripts.build_assets import transcode, probe_duration

class TestTranscode(unittest.TestCase):
    def test_two_second_clip_is_small_and_readable(self):
        pptx = Path(r"C:\Users\cxh17\Documents\Default Project\LAC_demo\LAC_demo_slides_1127.pptx")
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            with zipfile.ZipFile(pptx) as z:
                src = td / "media3.mp4"
                src.write_bytes(z.read("ppt/media/media3.mp4"))
            dst = transcode(src, td / "out.mp4", duration=2)
            self.assertTrue(dst.exists())
            self.assertLess(dst.stat().st_size, 2_000_000)
            self.assertLessEqual(probe_duration(dst), 2.5)
```

- [ ] **Step 7: Run it to verify it fails**

Run: `python -m unittest tests.test_build_assets.TestTranscode -v`
Expected: FAIL because `transcode`/`probe_duration` are incomplete.

- [ ] **Step 8: Implement `build()` and `probe_duration()`**

`build(pptx, out)` must: create `assets/video`, `assets/img`; transcode all 14 clips; convert the 15 static images (PNG kept as PNG, JPEG re-encoded quality 88, max width 1280); convert 14 posters to JPEG quality 82; write `assets/manifest.json` as a list of `{source, output, width, height, bytes, duration}`. `probe_duration` parses `ffmpeg -i` stderr for `Duration: HH:MM:SS.ss`. CLI: `python scripts/build_assets.py --pptx <path> --out .`.

- [ ] **Step 9: Run the transcode test to verify it passes**

Run: `python -m unittest tests.test_build_assets.TestTranscode -v`
Expected: PASS.

- [ ] **Step 10: Build the real assets and check the budget**

Run:

```bash
python scripts/build_assets.py --pptx "C:\Users\cxh17\Documents\Default Project\LAC_demo\LAC_demo_slides_1127.pptx" --out .
python -c "from pathlib import Path; fs=list(Path('assets/video').glob('*.mp4')); b=sum(p.stat().st_size for p in fs); m=max(p.stat().st_size for p in fs); print(f'{len(fs)} clips, {b/1e6:.1f} MB, largest {m/1e6:.2f} MB'); assert len(fs)==14 and b<=25_000_000 and m<=3_500_000"
```

Expected: `14` clips, total ≤ 25MB, largest ≤ 3.5MB.

- [ ] **Step 11: Commit**

```bash
git add .gitignore scripts/build_assets.py tests/test_build_assets.py assets
git commit -m "feat: extract and transcode LAC demo assets from deck"
```

---

### Task 2: Page skeleton, hero, nav, and the three questions

**Files:**
- Create: `index.html`
- Create: `assets/css/style.css`
- Create: `tests/test_site.py`

**Interfaces:**
- Produces DOM contract used by all later tasks: sections `#top`, `#questions`, `#select`, `#extract`, `#adapt`, `#follow`, `#results`, `#closing`; nav links `.nav-link[data-link="paper"]` and `[data-link="code"]` both `hidden`.
- Produces CSS variables `--bg --card --ink --muted --line --ref --robot --ok --fail --maxw` on `:root`; classes `.wrap`, `.section`, `.kicker`, `.h2`, `.lede`, `.question-card`, `.btn`.

- [ ] **Step 1: Write the failing hero test**

`tests/test_site.py`:

```python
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
```

- [ ] **Step 2: Run it to verify it fails**

Run: `python -m unittest tests.test_site -v`
Expected: FAIL with `FileNotFoundError` for `index.html`.

- [ ] **Step 3: Create `index.html` with the full section skeleton**

Head includes `<meta name="viewport" content="width=device-width, initial-scale=1">`, `<title>LAC · Contextualizing Latent Actions for In-Context Robot Manipulation</title>`, and `<link rel="stylesheet" href="assets/css/style.css">`. Body:

```html
<a class="skip-link" href="#questions">Skip to content</a>
<header class="site-nav"><div class="wrap">
  <a class="wordmark" href="#top">LAC</a>
  <nav aria-label="External links">
    <a class="btn" data-link="paper" hidden>Paper</a>
    <a class="btn" data-link="code" hidden>Code</a>
  </nav>
</div></header>
<main>
  <section id="top" class="hero">…eyebrow, h1, .lede, hero video slot…</section>
  <section id="questions" class="section">…three .question-card…</section>
  <section id="select" class="section"></section>
  <section id="extract" class="section"></section>
  <section id="adapt" class="section"></section>
  <section id="follow" class="section"></section>
  <section id="results" class="section"></section>
  <section id="closing" class="section"></section>
</main>
<nav id="progress-rail" aria-label="Sections"></nav>
<script src="assets/js/main.js" defer></script>
```

Copy for the questions is fixed (each `.question-card` contains `<span class="num">`, `<span class="name">`, then the question text):

| num | name | text |
|---|---|---|
| 01 | SELECT | Which reference stage should the robot consult now? |
| 02 | EXTRACT | How should that stage change future prediction? |
| 03 | ADAPT | How should it be adapted to the current scene? |

- [ ] **Step 4: Add base CSS tokens and layout**

```css
:root{--bg:#FBFAF8;--card:#fff;--ink:#0F172A;--muted:#64748B;--line:#E7E5E4;
--ref:#B45309;--robot:#1D4ED8;--ok:#047857;--fail:#B91C1C;--maxw:1180px}
body{margin:0;background:var(--bg);color:var(--ink);
font:17px/1.65 Inter,"Helvetica Neue",Arial,"Noto Sans SC",system-ui,sans-serif}
.wrap{max-width:var(--maxw);margin-inline:auto;padding-inline:24px}
.section{padding-block:clamp(64px,9vw,120px);border-top:1px solid var(--line)}
```

Hero H1 `clamp(34px, 5.2vw, 64px)`, `.lede` max-width `62ch`, `.question-card` 3-column grid collapsing to 1 column at `768px`. Add `:focus-visible{outline:2px solid var(--robot);outline-offset:3px}`.

- [ ] **Step 5: Run the tests to verify they pass**

Run: `python -m unittest tests.test_site -v`
Expected: PASS (3 tests).

- [ ] **Step 6: Commit**

```bash
git add index.html assets/css/style.css tests/test_site.py
git commit -m "feat: add page skeleton, hero, and three-question overview"
```

---

### Task 3: SELECT and EXTRACT sections

**Files:**
- Modify: `index.html` (`#select`, `#extract`)
- Modify: `assets/css/style.css`
- Create: `assets/js/main.js`

**Interfaces:**
- Consumes: `assets/img/ref_frame_01..10.jpg`, `observation.png`, `attention_current.png`, `attention_start.png`, `attention_end.png`.
- Produces: `.timeline` with 10 `img.ref-frame`; `.bracket` with `data-interval="0"`; `.locator-flow`; `.extract-flow`; `setupLocator(root: Element): void` invoked on `DOMContentLoaded`.

- [ ] **Step 1: Write the failing section tests**

Append to `tests/test_site.py`:

```python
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
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m unittest tests.test_site.TestSelect tests.test_site.TestExtract -v`
Expected: FAIL because the sections are empty.

- [ ] **Step 3: Build SELECT markup**

```
kicker 01 · SELECT
h2 Which stage should the robot consult?
p The locator reads the current observation and predicts the matching interval in the human video.
  The interval is re-localized from every new frame — not advanced at a fixed rate.

[ human reference ]
[ 10 ref frames on a hairline ]
   └ orange bracket ŝ────ê
[ Locator ] ← [ DINO ] ← [ current observation image + attention_current.png ]
caption: The bracket is re-predicted, not advanced on a schedule.
```

The bracket is an absolutely positioned element over the frame strip; its left/width are set from `data-start`/`data-end` percentages. Keep it static at `12% → 38%` when JS is unavailable.

- [ ] **Step 4: Build EXTRACT markup**

```
kicker 02 · EXTRACT
h2 How is the reference used for future prediction?
p A frozen latent action model encodes the selected state change into a latent action z_r. No action labels are used.

[ŝ frame] ┐
          ├→ [ DINO attention ŝ/ê ] → [ LAM Encoder ] → ( z_r )
[ê frame] ┘
chips: frozen / no action labels
```

Use `ref_frame_02.jpg` for ŝ and `ref_frame_04.jpg` for ê; captions `start ŝ` / `end ê`.

- [ ] **Step 5: Add section CSS**

Timeline strip: `display:grid;grid-template-columns:repeat(10,1fr);gap:6px`. Bracket: `position:absolute;top:-10px;border-top:4px solid var(--ref)` with end ticks. Below `768px`, stack timeline above observation and hide the DINO heatmap caption if space is tight.

- [ ] **Step 6: Add the locator animation in `assets/js/main.js`**

```js
function setupLocator(root) {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const bracket = root.querySelector(".bracket");
  const states = [{start: 12, end: 38}, {start: 34, end: 58}, {start: 56, end: 82}];
  let i = 0;
  setInterval(() => {
    i = (i + 1) % states.length;
    bracket.style.left = states[i].start + "%";
    bracket.style.width = (states[i].end - states[i].start) + "%";
  }, 5000);
}
window.setupLocator = setupLocator;
```

Call it from a `DOMContentLoaded` listener when `#select` exists. `main.js` is a plain deferred script, not an ES module: attach every setup function to `window` (no `export`).

- [ ] **Step 7: Run tests and check in browser**

Run: `python -m unittest tests.test_site -v`
Expected: PASS.

Then `python -m http.server 8000` and open `http://localhost:8000/#select`; at 1440px confirm the bracket sits over frames and moves once after 5s; at 390px confirm no horizontal scroll.

- [ ] **Step 8: Commit**

```bash
git add index.html assets/css/style.css assets/js/main.js tests/test_site.py
git commit -m "feat: add SELECT and EXTRACT sections with locator timeline"
```

---

### Task 4: ADAPT architecture diagram

**Files:**
- Modify: `index.html` (`#adapt`)
- Modify: `assets/css/style.css`

**Interfaces:**
- Consumes: `observation.png`, `subgoal.png`.
- Produces: `.arch` grid with nodes `.arch-node` labelled `Observation + Instruction`, `VLM Encoder`, `z_b`, `z_r`, `Contextualize`, `z_d`, `Subgoal`, `Action Head`, `A_t`; inline `<svg class="arch-arrow">` connectors.

- [ ] **Step 1: Write the failing tests**

```python
class TestAdapt(unittest.TestCase):
    def test_all_nodes_present(self):
        text = soup.select_one("#adapt").get_text(" ", strip=True)
        for label in ("Observation + Instruction", "VLM Encoder", "z_b", "z_r",
                      "Contextualize", "z_d", "Subgoal", "Action Head", "A_t"):
            self.assertIn(label, text)

    def test_subgoal_is_labelled_as_visualization(self):
        text = soup.select_one("#adapt").get_text(" ", strip=True).lower()
        self.assertIn("nearest-neighbor visualization", text)
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m unittest tests.test_site.TestAdapt -v`
Expected: FAIL.

- [ ] **Step 3: Build the diagram**

Desktop layout: two rows. Top row `Observation + Instruction → VLM Encoder → z_b` and then down into Contextualize. Bottom row `z_r → Contextualize → z_d → Subgoal` and up into `Action Head`; `Action Head → A_t`. Use CSS grid with named areas and inline SVG arrows positioned in the gaps. Instruction bubble text: `"Put the objects into the drawer."`

Under `768px`, switch to a single column ordered: Observation + Instruction → VLM Encoder → z_b → Contextualize → z_d → Subgoal → Action Head → A_t, with `z_r` directly above Contextualize and arrows replaced by 1px vertical lines. Write `z_r`, `z_b`, `z_d`, `A_t` as literal text (no `<sub>`), so the copy stays searchable and matches the tests.

- [ ] **Step 4: Add styles and caption**

Nodes: white card, 1px `var(--line)`, radius 12px, 16–18px label. `z_*` capsules use `border-radius:999px`. Arrows use `stroke: var(--ok)` at 3px. Caption under the subgoal image: `Visual subgoal shown via DINO nearest-neighbor visualization.`

- [ ] **Step 5: Run tests and inspect**

Run: `python -m unittest tests.test_site -v` → PASS.
Open `http://localhost:8000/#adapt` at 1440px and 390px; confirm the reading order matches the description and nothing overlaps.

- [ ] **Step 6: Commit**

```bash
git add index.html assets/css/style.css tests/test_site.py
git commit -m "feat: add ADAPT architecture diagram"
```

---

### Task 5: FOLLOW and RESULTS video sections

**Files:**
- Modify: `index.html` (`#follow`, `#results`, hero video)
- Modify: `assets/css/style.css`
- Modify: `assets/js/main.js`

**Interfaces:**
- Consumes: all 14 `assets/video/*.mp4` and `poster_*.jpg`.
- Produces: `video[data-autoplay]` (6 in FOLLOW, 8 in RESULTS, 1 hero), each with `poster`, `muted`, `playsinline`, `loop`, `preload="none"` and a sibling `button.video-toggle`; `setupVideos(): void` and `toggleVideo(btn: HTMLButtonElement): void`.

- [ ] **Step 1: Write the failing video tests**

```python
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
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m unittest tests.test_site.TestVideos -v`
Expected: FAIL.

- [ ] **Step 3: Build FOLLOW**

```
kicker 04 · FOLLOW
h2 LAC follows the human reference.
p Same instruction, two different references. LAC follows the demonstrated object; Zero-WAM follows the wrong one.

grid 3 columns: Human ref | LAC | Zero-WAM
row A: follow_a_human / follow_a_lac / follow_a_zero
row B: follow_b_human / follow_b_lac / follow_b_zero
row labels: "Instruction A — Move the orange tube into the corresponding slot of the blue tube in the upper rack."
            "Instruction B — Move the blue tube into the corresponding slot of the orange tube in the upper rack."
overlays: every LAC cell "Succeeds in following"; row A Zero-WAM "Fails to grasp the correct tube"; row B Zero-WAM "Grasps the wrong tube"
small: Robot videos speed up by 2×.
```

Each cell is a `<figure class="compare-cell">` with `<video data-slot="…" data-autoplay poster="assets/img/poster_….jpg" muted playsinline loop preload="none" aria-label="…"><source src="assets/video/….mp4" type="video/mp4"></video>` and a `<button class="video-toggle" aria-label="Pause …">`.

- [ ] **Step 4: Build RESULTS**

Four `<article class="task-card">` in a 2×2 grid (1 column below 768px). Each contains two `.video-card`s side by side with the labels `LAC` and `Zero-WAM`, plus a footer line:

| Task | LAC | Zero-WAM | Badge |
|---|---|---|---|
| Tray arrangement | 1.0 · 33.4s | 1.0 · 64.4s | +17.5% |
| Drawer storage | 1.0 · 44.0s | 0.0 · 59.6s | +43.4% |
| Tower building | 0.875 · 88.0s | 0.625 · 176.0s | +43.8% |
| Tube transfer | 1.0 · 25.7s | 1.0 · 50.7s | +27.5% |

Footer copy: `Robot videos speed up by 2×. Shown clips are representative rollouts, not the success rate.` The badge sits on the card corner, green for positive.

- [ ] **Step 5: Add the hero video**

Same structure with `data-slot="hero"`, `tube_lac.mp4`, poster `poster_tube_lac.jpg`, label `REAL ROBOT · TUBE TRANSFER`, and `autoplay` removed; JS starts it after `load` only if it is in view.

- [ ] **Step 6: Write `setupVideos`**

```js
function setupVideos() {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const videos = [...document.querySelectorAll("video[data-autoplay]")];
  videos.forEach((v) => {
    const btn = v.parentElement.querySelector(".video-toggle");
    const sync = () => {
      btn.classList.toggle("is-playing", !v.paused);
      btn.setAttribute("aria-label", v.paused ? "Play video" : "Pause video");
    };
    btn.addEventListener("click", () => {
      if (v.paused) v.play().catch(() => {}); else v.pause();
    });
    v.addEventListener("play", sync); v.addEventListener("pause", sync);
    if (!reduced) {
      new IntersectionObserver(([e]) => {
        if (e.isIntersecting) v.play().catch(() => {}); else v.pause();
      }, {threshold: 0.5}).observe(v);
    }
    sync();
  });
}
```

Threshold `0.5` means a tall phone viewport may never reach 50% for the hero; also start the hero on `load` when `getBoundingClientRect().top < innerHeight`.

- [ ] **Step 7: Add video CSS**

`video{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;background:#000;border-radius:12px}`. FOLLOW cells carry `data-kind="human"` (`aspect-ratio:4/3`) or `data-kind="robot"` (`aspect-ratio:3/2`); RESULTS cards use `3/2`. Toggle button: 44×44px, bottom-right, semi-transparent black circle, white icon; visible on hover and always visible on touch (`@media (hover:none)`).

- [ ] **Step 8: Run tests and verify playback**

Run: `python -m unittest tests.test_site -v` → PASS.
Serve the site and in the browser console at `/#follow`:

```js
[...document.querySelectorAll("#follow video")].map(v => [v.dataset.slot, v.paused])
```

Expected: all `false` after the section is in view. Scroll away and re-run: all `true`. Emulate reduced motion and reload: all `true` until a toggle is clicked.

- [ ] **Step 9: Commit**

```bash
git add index.html assets/css/style.css assets/js/main.js tests/test_site.py
git commit -m "feat: add FOLLOW and RESULTS video grids with lazy playback"
```

---

### Task 6: Progress rail, reveal, closing, and responsive/accessibility polish

**Files:**
- Modify: `index.html` (`#closing`, `#progress-rail`)
- Modify: `assets/css/style.css`
- Modify: `assets/js/main.js`
- Modify: `tests/test_site.py`

**Interfaces:**
- Produces: `#progress-rail a[href="#select"]` … `a[href="#results"]` (5 links); `.reveal` on section inners; `setupRail(): void`, `setupReveal(): void`.

- [ ] **Step 1: Write the failing tests**

```python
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
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m unittest tests.test_site.TestRailAndClosing -v`
Expected: FAIL.

- [ ] **Step 3: Add the closing section and rail markup**

Closing: large line `One video. No action labels. No fine-tuning.`, then hidden Paper/Code buttons mirroring the nav. Footer: `LAC · Contextualizing Latent Actions for In-Context Robot Manipulation`.

Rail: `<nav id="progress-rail" aria-label="Sections"><a href="#select" data-label="Select">01</a>…</nav>`, fixed right center on desktop, hidden below `1024px`.

- [ ] **Step 4: Add rail and reveal behaviour**

`setupRail`: IntersectionObserver on the five sections at `threshold: 0.3`, `rootMargin: "-20% 0px -55% 0px"`; on change set `aria-current="true"` on the matching link. Clicking a link uses default anchor scrolling (CSS `scroll-behavior:smooth`), which is disabled by reduced-motion CSS.

`setupReveal`: add `.reveal` to each `.section > .wrap`; observer adds `.is-visible` at `threshold:0.15`; if reduced motion, add immediately. CSS: `.reveal{opacity:0;transform:translateY(12px)} .reveal.is-visible{opacity:1;transform:none;transition:opacity .3s,transform .3s}`.

- [ ] **Step 5: Add reduced-motion and responsive rules**

```css
@media (prefers-reduced-motion: reduce){
  html{scroll-behavior:auto}
  .reveal{opacity:1;transform:none;transition:none}
}
@media (max-width:1024px){#progress-rail{display:none}}
@media (max-width:768px){.questions,.follow-grid,.results-grid{grid-template-columns:1fr}}
@media (max-width:560px){.wrap{padding-inline:16px}.lede{font-size:16px}}
```

- [ ] **Step 6: Run tests and do the overflow/keyboard checks**

Run: `python -m unittest tests.test_site -v` → PASS.

In the browser at 390×844:

```js
document.documentElement.scrollWidth <= window.innerWidth   // expected true
```

Tab through the page: skip link appears first, every video toggle is reachable, focus ring visible. Enable reduced motion and confirm sections are visible without scrolling (no opacity 0).

- [ ] **Step 7: Commit**

```bash
git add index.html assets/css/style.css assets/js/main.js tests/test_site.py
git commit -m "feat: add progress rail, reveal, and responsive polish"
```

---

### Task 7: Broken-link/size checker, README, final QA

**Files:**
- Create: `scripts/check_site.py`
- Create: `README.md`
- Create: `.nojekyll`

**Interfaces:**
- Produces: `python scripts/check_site.py` exit 0 on success, non-zero with a list of failures otherwise.

- [ ] **Step 1: Write `scripts/check_site.py` and run it**

It must:

1. Parse `index.html` for `src`/`href` values starting with `assets/`; assert every target exists (case-sensitive).
2. Assert 15 `<video>` elements exist (1 hero + 6 follow + 8 results), each with `poster`, `preload="none"`, `muted`, `playsinline`.
3. Assert every `assets/video/*.mp4` is referenced at least once and no unreferenced clips remain.
4. Sum `assets/video` bytes and assert ≤ 25MB; assert the largest ≤ 3.5MB.
5. Print `OK: 15 videos, X MB, all local assets resolve.`

Run:

```bash
python scripts/check_site.py
```

Expected: `OK: …` and exit code 0. If it fails, fix the HTML/asset paths, not the checker.

- [ ] **Step 2: Write the README**

Include: what the page is, `python -m http.server 8000`, asset build command with the source PPTX path, media mapping table pointer (spec §8), size budget, “local preview only during anonymity; publish only after clearance”, and the credit line for the deck.

- [ ] **Step 3: Full desktop and mobile QA**

Serve locally and check at 1440×900 and 390×844:

- Hero loads poster before video; no layout jump when video starts.
- SELECT bracket moves after 5s; EXTRACT flow reads left-to-right.
- ADAPT arrows connect the intended nodes; no overlapping labels.
- FOLLOW all six videos play; LAC/Zero-WAM overlays are legible.
- RESULTS 2×2 grid shows all eight videos and four badges; mobile is a single column.
- Rail highlights the current section and is hidden on mobile.
- Console has no errors or 404s; `python scripts/check_site.py` passes.

- [ ] **Step 4: Commit**

```bash
git add scripts/check_site.py README.md .nojekyll
git commit -m "docs: add site checker, README, and local preview notes"
```

---

### Task 8: Placeholder gallery assets

**Files:**
- Create: `scripts/build_placeholders.py`
- Create: `assets/video/ph_*.mp4` (32), `assets/img/ph_*.jpg` (32), `assets/placeholders.json`

**Interfaces:**
- Groups: `standard`, `unseen-object`, `unseen-background`, `new-task`.
- Tasks: `tube`, `tray`, `drawer`, `tower` for the first three groups; `task-1`..`task-4` for `new-task`.
- Methods: `lac`, `zero`.
- Output names: `ph_<group>_<task>_<method>.mp4` / `.jpg`; captions in `assets/placeholders.json`.

- [ ] **Step 1: Write `scripts/build_placeholders.py`** using PIL for the 1280×720 slate and `imageio_ffmpeg` for a 2s H.264 encode (`-crf 28 -pix_fmt yuv420p -an -movflags +faststart`). Slate includes group label, task name, method, and `PLACEHOLDER · REPLACE WITH FINAL CLIP`.
- [ ] **Step 2: Run it and verify 32 clips + 32 posters, total < 2MB.**
- [ ] **Step 3: Delete the seven unused result clips/posters, keep `tube_lac` + hero poster, and refresh `assets/manifest.json`.**
- [ ] **Step 4: Commit.**

### Task 9: Gallery markup, styles, and behaviour

**Files:**
- Modify: `index.html`, `assets/css/style.css`, `assets/js/main.js`

**Interfaces:**
- `#results` contains `.gallery-tabs [role=tab]` ×4, one `#gallery-video`, `.gallery-caption`, `.gallery-panel [role=tabpanel]` ×4, and two `.control-row` groups per panel (Model ×2, Task ×4).
- Task options expose `data-video-lac`, `data-poster-lac`, `data-video-zero`, `data-poster-zero`; one option per row carries `aria-pressed="true"`.
- `setupGallery()` handles tabs, option selection, source swap, play/pause, and `aria-pressed`.

- [ ] **Step 1: Replace the old `.results-grid` markup with the gallery.**
- [ ] **Step 2: Add gallery CSS** (tabs, stage, 16:9 player, pill option rows, placeholder badge, mobile tab scroll).
- [ ] **Step 3: Implement `setupGallery()`** and call it on `DOMContentLoaded`.
- [ ] **Step 4: Browser check** tabs, options, play/pause, keyboard focus, 390px overflow, console clean.

### Task 10: Tests, checker, docs

**Files:**
- Modify: `tests/test_site.py`, `scripts/check_site.py`, `README.md`

- [ ] **Step 1: Replace the RESULTS tests** with gallery structure tests (4 tabs, 24 options, 16 task buttons with four variants, main video, no `.task-card`/`.badge`).
- [ ] **Step 2: Update `check_site.py`** to expect 8 `<video>` (hero + 6 follow + 1 gallery), 32 placeholder clips, per-task `data-video-*` references, and the placeholder-badge copy.
- [ ] **Step 3: Update README** with the gallery, placeholder status, and how to swap in final clips.
- [ ] **Step 4: Run `python -m unittest discover -s tests` and `python scripts/check_site.py`; commit.**

### Task 11: SELECT multi-query timeline

**Files:**
- Create: `scripts/build_select_assets.py`, `assets/select.json`, `assets/img/select_*.jpg`
- Modify: `index.html`, `assets/css/style.css`, `assets/js/main.js`, `tests/test_site.py`, `scripts/check_site.py`, `README.md`

**Interfaces:**
- `#select` contains `.select-axis` with 6 `.select-ref img`, `.select-rows` with 6 `.select-row` buttons, and `#select-detail` with `#select-obs`, `#select-start`, `#select-end`, `#select-start-label`, `#select-end-label`, `#select-query-label`.
- Rows expose `data-index`, `data-start`, `data-end`, `data-start-frame`, `data-end-frame`.
- `setupSelect()` selects a row, updates detail images/labels, and handles `aria-pressed`.

- [ ] **Step 1: Build the select assets** from the episode 11 composite and reference video; verify 32 images and that frame ranges match the table in the spec.
- [ ] **Step 2: Write failing SELECT tests** (6 rows, 6 timeline frames, detail ids, first row selected, interval labels).
- [ ] **Step 3: Replace the SELECT markup and CSS** with the timeline matrix; remove the old bracket/attention/flow markup and `setupLocator`.
- [ ] **Step 4: Implement `setupSelect()`** and verify clicks/keys, detail updates, mobile width.
- [ ] **Step 5: Update `check_site.py` and README; run tests; browser QA; commit.**

---

## Self-Review

**Spec coverage:** Hero/nav/questions (Task 2), SELECT (3), EXTRACT (3), ADAPT (4), FOLLOW/RESULTS (5), closing/rail/a11y/responsive (6), asset pipeline and mapping (1), local-only deployment/README (7). Visual tokens in Task 2; video budget and lazy playback in Tasks 1/5/7; numbers from 1127 in Task 5; hidden links/authors in Task 2.

**Type consistency:** DOM contract (`data-slot`, `.video-toggle`, `#progress-rail`, `.reveal`, section IDs) is introduced in Task 2/5/6 and used unchanged in Tasks 5–7. `transcode`/`build` signatures are defined once in Task 1. `setupLocator`, `setupVideos`, `setupRail`, `setupReveal` are plain functions attached to `window` (no module imports) because `main.js` is loaded with `defer`.

**Open item:** the Paper/Code URLs and author list are intentionally absent; the buttons stay `hidden` and Task 7's checker ignores hidden external links.
