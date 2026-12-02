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
    for node in soup.select("[src], [href], [data-poster]"):
        value = node.get("src") or node.get("href") or node.get("data-poster") or ""
        if not value.startswith("assets/"):
            continue
        referenced.add(value)
        if value not in on_disk:
            problems.append(f"missing asset (case-sensitive): {value}")

    videos = soup.select("video")
    if len(videos) != 15:
        problems.append(f"expected 15 videos (1 hero + 6 follow + 8 results), found {len(videos)}")
    for section, expected in (("#follow", 6), ("#results", 8)):
        found = len(soup.select(f"{section} video"))
        if found != expected:
            problems.append(f"{section}: expected {expected} videos, found {found}")

    for video in videos:
        for attr in ("preload", "muted", "playsinline"):
            if not video.has_attr(attr):
                problems.append(f"video {video.get('data-slot')}: missing {attr}")
        if not (video.get("poster") or video.get("data-poster")):
            problems.append(f"video {video.get('data-slot')}: missing poster")
        if video.get("preload") != "none":
            problems.append(f"video {video.get('data-slot')}: preload is {video.get('preload')!r}")
        if not video.parent.select_one("button.video-toggle"):
            problems.append(f"video {video.get('data-slot')}: no .video-toggle in its frame")

    for img in soup.select("img"):
        if img.get("loading") != "lazy":
            problems.append(f"image {img.get('src')}: not lazy-loaded")

    clips = sorted((ROOT / "assets" / "video").glob("*.mp4"))
    clip_names = {p.relative_to(ROOT).as_posix() for p in clips}
    if len(clips) != 14:
        problems.append(f"expected 14 clips on disk, found {len(clips)}")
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
