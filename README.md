# LAC demo page

A static, single-page scroll narrative for **Contextualizing Latent Actions for In-Context Robot Manipulation**. It presents the seven-slide demo deck with the original robot videos, rebuilt diagrams, and no build step.

The results section is a video gallery: four real-robot experiment groups, a Model row (LAC / Zero-WAM), a Task row, and a human-reference / robot video pair. The Standard group uses the deck's four real rollouts per method plus human references. The other three groups (36 clips) remain generated placeholder slates until their media is cleared.

The page is plain HTML, CSS, and JavaScript. It has no backend, no framework, no CDN, and no analytics.

## Preview locally

```bash
pip install -r requirements-dev.txt
python -m http.server 8000
```

Then open <http://localhost:8000/>. The page itself has no Python dependency; the packages are only for the asset build and the checks.

## Rebuild the media

The videos, frames, posters, and manifest are extracted from the source deck:

```bash
python scripts/build_assets.py \
  --pptx "C:/Users/cxh17/Documents/Default Project/LAC_demo/LAC_demo_slides_1127.pptx" \
  --out .
```

This writes:

- `assets/video/*.mp4` — 14 muted H.264 clips, 720p or smaller, `+faststart`
- `assets/img/ref_frame_01..10.jpg` — the human reference timeline
- `assets/img/observation.png`, `dino_feature_*.png`, `subgoal.png` — static model visuals
- `assets/img/poster_*.jpg` — one poster per clip
- `assets/manifest.json` — source, size, dimensions, and duration for every asset

The real Standard-group clips are restored on 2026-12-08 and rebuilt from the supplied sources:

```bash
python scripts/build_standard_assets.py \
  --robot-dir "C:/Users/cxh17/Pictures/新建文件夹" \
  --human-dir "C:/Users/cxh17/Pictures/Camera Roll" \
  --out .
```

It writes `assets/video/standard_{task}_{human,lac,zero}.mp4` and matching posters. Robot clips are sped up 2× and encoded at 960×540; human clips stay in real time at 960×720. Task-to-folder mapping: tray ← Camera Roll 1, tower ← 2, drawer ← 3, tube ← 4; each uses the first complete demonstration in variant 1. The gallery task buttons follow that order and default to Tray arrangement. The other three groups still come from `build_placeholders.py`.

## Rebuild the gallery placeholders

`scripts/build_placeholders.py` draws each slate with PIL and encodes a 2-second muted H.264 clip:

```bash
python scripts/build_placeholders.py --out .
```

It writes the 36 remaining `assets/video/ph_*.mp4`, `assets/img/ph_*.jpg`, and `assets/placeholders.json` for Unseen objects, Unseen backgrounds, and New tasks. To swap in real clips later, replace the six path attributes on the matching task button (`data-video-human`, `data-poster-human`, `data-video-lac`, `data-poster-lac`, `data-video-zero`, `data-poster-zero`) in `index.html`, add `data-real="true"`, and remove the `ph_` prefix; no JS changes are needed.

## Rebuild the SELECT timeline

Unzip `episode_0005_viz_bundle.zip`, then crop the ten-query timeline from the episode 5 bundle (drawer_1) and its human reference video:

```bash
unzip episode_0005_viz_bundle.zip -d episode_0005_viz_bundle
python scripts/build_select_assets.py \
  --viz "C:/Users/cxh17/Downloads/episode_0005_viz_bundle/episode_0005_reference_viz.png" \
  --video "C:/Users/cxh17/Downloads/episode_0005_viz_bundle/reference_WIN_20261025_15_42_09_Pro.mp4" \
  --out .
```

It writes `assets/img/select_obs_*.jpg`, `select_start_*.jpg`, `select_end_*.jpg`, `select_ref_*.jpg`, and `assets/select.json` (ten queries — the figure's steps 0,2,…,18 from the bundle's 27 traces — plus frame intervals and timeline samples).

The media-to-slide mapping and the copy for each section live in [`docs/superpowers/specs/2026-12-02-lac-demo-site-design.md`](docs/superpowers/specs/2026-12-02-lac-demo-site-design.md). Result numbers come from the 1127 deck; SELECT intervals come from the episode 5 bundle.

## Checks

```bash
python -m unittest discover -s tests -v   # markup and asset-pipeline tests
python scripts/check_site.py              # missing assets, video attributes, size budget
```

`check_site.py` exits non-zero if a local `assets/` reference is missing, a video lacks its poster (`poster` or the deferred `data-poster`)/`preload="none"`/`muted`/`playsinline`/toggle, a task option lacks any of the human/LAC/Zero videos or posters, an image is not lazy-loaded, a clip is unreferenced, or the media budget is exceeded.

The transcode test needs the source deck. It reads `LAC_DECK` (defaulting to the author's local path) and skips when the file is absent:

```bash
LAC_DECK=/path/to/LAC_demo_slides_1127.pptx python -m unittest discover -s tests -v
```

## Budget

- 55 clips on disk: 19 real (7 deck + 12 Standard) + 36 gallery placeholders, currently 17.9 MB total.
- Limits enforced by `check_site.py`: 25 MB total, 3.5 MB per clip.
- First screen (HTML + CSS + JS + hero poster): about 103 KB before video.
- Every video is `preload="none"` and plays only while in view; FOLLOW posters are attached only once the clip comes within 800px of the viewport.
- The gallery shows the human reference on the left and the robot clip on the right; changing the Model swaps only the robot, while changing the Task swaps both.
- Below-fold images are `loading="lazy"`, so the first screen stays close to the hero poster.

## Published site

The page is live at **https://cxh-cxh.github.io/lac-demo/** via GitHub Pages, served from the `main` branch root. `.nojekyll` keeps asset folders from being ignored.

The repository and the Pages site are public. Because Pages serves the repository root, `docs/`, `tests/`, and `scripts/` are publicly readable as well. The page includes real-robot footage; confirm anonymity and footage clearance before promoting it beyond this link.

## Credit

Source deck: `LAC_demo_slides_1127.pptx`. Standard robot clips are the paper's real-robot rollouts and are shown at 2× speed; Standard human references play in real time. The other gallery groups are generated placeholders, not experimental results.
