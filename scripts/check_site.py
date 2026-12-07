"""Fail if the local LAC demo page references a missing asset or exceeds budget."""

import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
VIDEO_BUDGET = 25_000_000
CLIP_BUDGET = 3_500_000


def asset_paths() -> set[str]:
    assets = ROOT / "assets"
    return {p.relative_to(ROOT).as_posix() for p in assets.rglob("*") if p.is_file()}


def main() -> int:
    problems: list[str] = []
    soup = BeautifulSoup(INDEX.read_text(encoding="utf8"), "html.parser")
    on_disk = asset_paths()

    referenced = set()
    ref_attrs = ("src", "href", "data-poster", "data-video",
                 "data-poster-human", "data-poster-lac", "data-poster-zero", "data-video-human", "data-video-lac", "data-video-zero")
    for node in soup.select(", ".join(f"[{attr}]" for attr in ref_attrs)):
        for attr in ref_attrs:
            value = node.get(attr)
            if not value or not str(value).startswith("assets/"):
                continue
            referenced.add(value)
            if value not in on_disk:
                problems.append(f"missing asset (case-sensitive): {value}")

    videos = soup.select("video")
    if len(videos) != 9:
        problems.append(f"expected 9 videos (1 hero + 6 follow + 2 gallery), found {len(videos)}")
    for section, expected in (("#follow", 6), ("#results", 2)):
        found = len(soup.select(f"{section} video"))
        if found != expected:
            problems.append(f"{section}: expected {expected} videos, found {found}")

    for video in videos:
        label = video.get("data-slot") or video.get("id") or "video"
        for attr in ("preload", "muted", "playsinline"):
            if not video.has_attr(attr):
                problems.append(f"{label}: missing {attr}")
        if not (video.get("poster") or video.get("data-poster")):
            problems.append(f"{label}: missing poster")
        if video.get("preload") != "none":
            problems.append(f"{label}: preload is {video.get('preload')!r}")
        if not video.parent.select_one("button.video-toggle"):
            problems.append(f"{label}: no .video-toggle in its frame")

    options = soup.select(".gallery-option")
    if len(options) != 24:
        problems.append(f"expected 24 gallery options (8 model + 16 task), found {len(options)}")
    task_options = soup.select(".gallery-option[data-task]")
    if len(task_options) != 16:
        problems.append(f"expected 16 task options, found {len(task_options)}")
    for task in task_options:
        is_real = task.get("data-real") == "true"
        for method in ("human", "lac", "zero"):
            for attr in (f"data-video-{method}", f"data-poster-{method}"):
                if not task.get(attr):
                    problems.append(f"task option: missing {attr}")
            video = task.get(f"data-video-{method}", "")
            poster = task.get(f"data-poster-{method}", "")
            if is_real:
                if video.startswith("assets/video/ph_"):
                    problems.append(f"task {task.get('data-task')}: real media still uses {video}")
                if poster.startswith("assets/img/ph_"):
                    problems.append(f"task {task.get('data-task')}: real poster still uses {poster}")
            else:
                if not video.startswith("assets/video/ph_"):
                    problems.append(f"task {task.get('data-task')}: placeholder expected, found {video}")
                if not poster.startswith("assets/img/ph_"):
                    problems.append(f"task {task.get('data-task')}: placeholder poster expected, found {poster}")
    for panel in soup.select('[role="tabpanel"]'):
        for attr in ("data-method", "data-task"):
            selected = panel.select(f'.gallery-option[{attr}][aria-pressed="true"]')
            if len(selected) != 1:
                problems.append(f"{panel.get('id')}: expected 1 selected {attr}, found {len(selected)}")
    if not soup.select_one(".gallery-badge"):
        problems.append("gallery: missing .gallery-badge")

    select_rows = soup.select("#select .select-row")
    if len(select_rows) != 10:
        problems.append(f"expected 10 SELECT query rows, found {len(select_rows)}")
    select_refs = soup.select("#select .select-ref img")
    if len(select_refs) != 10:
        problems.append(f"expected 10 SELECT reference frames, found {len(select_refs)}")
    for row in select_rows:
        for attr in ("data-query", "data-start-frame", "data-end-frame", "data-obs",
                     "data-start-img", "data-end-img"):
            if not row.get(attr):
                problems.append(f"SELECT row: missing {attr}")

    for img in soup.select("img"):
        if img.get("loading") != "lazy":
            problems.append(f"image {img.get('src')}: not lazy-loaded")

    clips = sorted((ROOT / "assets" / "video").glob("*.mp4"))
    clip_names = {p.relative_to(ROOT).as_posix() for p in clips}
    if len(clips) != 55:
        problems.append(f"expected 55 clips on disk (19 real + 36 placeholders), found {len(clips)}")
    for name in sorted(clip_names - referenced):
        problems.append(f"clip on disk but never referenced: {name}")
    for name in sorted(referenced - clip_names):
        if name.endswith(".mp4"):
            problems.append(f"clip referenced but not on disk: {name}")

    total = sum(p.stat().st_size for p in clips)
    largest = max((p.stat().st_size for p in clips), default=0)
    if total > VIDEO_BUDGET:
        problems.append(f"video total {total / 1e6:.1f}MB exceeds {VIDEO_BUDGET / 1e6:.0f}MB")
    if largest > CLIP_BUDGET:
        problems.append(f"largest clip {largest / 1e6:.2f}MB exceeds {CLIP_BUDGET / 1e6:.1f}MB")

    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1

    print(f"OK: {len(videos)} videos, {total / 1e6:.1f} MB, all local assets resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
