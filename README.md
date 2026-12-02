# LAC demo page

A static, single-page scroll narrative for **Contextualizing Latent Actions for In-Context Robot Manipulation**. It presents the seven-slide demo deck with the original robot videos, rebuilt diagrams, and no build step.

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
- `assets/img/observation.png`, `attention_*.png`, `subgoal.png` — static model visuals
- `assets/img/poster_*.jpg` — one poster per clip
- `assets/manifest.json` — source, size, dimensions, and duration for every asset

The media-to-slide mapping and the copy for each section live in [`docs/superpowers/specs/2026-12-02-lac-demo-site-design.md`](docs/superpowers/specs/2026-12-02-lac-demo-site-design.md). All numbers come from the 1127 deck.

## Checks

```bash
python -m unittest discover -s tests -v   # markup and asset-pipeline tests
python scripts/check_site.py              # missing assets, video attributes, size budget
```

`check_site.py` exits non-zero if a local `assets/` reference is missing, a video lacks its poster (`poster` or the deferred `data-poster`)/`preload="none"`/`muted`/`playsinline`/toggle, an image is not lazy-loaded, a clip is unreferenced, or the media budget is exceeded.

The transcode test needs the source deck. It reads `LAC_DECK` (defaulting to the author's local path) and skips when the file is absent:

```bash
LAC_DECK=/path/to/LAC_demo_slides_1127.pptx python -m unittest discover -s tests -v
```

## Budget

- 14 clips, currently 21.2 MB total, largest 3.41 MB.
- Limits enforced by `check_site.py`: 25 MB total, 3.5 MB per clip.
- First screen (HTML + CSS + JS + hero poster): about 103 KB before video.
- Every video is `preload="none"` and plays only while in view; its poster is attached only once the clip comes within 800px of the viewport.
- Below-fold images are `loading="lazy"`, so the first screen stays close to the hero poster.

## Publishing

**This repository is a local preview only while the paper is under double-blind review.** Do not create a public remote, enable GitHub Pages, or publish the videos until anonymity is lifted and the footage (which includes hands) is cleared for release.

After clearance, the page can be served directly from the repository root on GitHub Pages; `.nojekyll` keeps asset folders from being ignored.

## Credit

Source deck: `LAC_demo_slides_1127.pptx`. Video clips are from the paper's real-robot rollouts and are shown at 2× speed.
