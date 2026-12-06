"""Crop the SELECT timeline assets from the episode 11 reference visualization."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

# Grid measured on episode_0011_reference_viz.png (3394 x 3294).
COLUMNS = [340, 849, 1358, 1866, 2375, 2884]
ROW_OBS = 289
ROW_START = 884
ROW_END = 1480
CELL = 480

QUERIES = [
    {"t": "t0", "step": 0, "start": 15.4, "end": 33.9, "start_frame": 15, "end_frame": 34},
    {"t": "t2", "step": 60, "start": 41.9, "end": 55.6, "start_frame": 42, "end_frame": 56},
    {"t": "t4", "step": 120, "start": 70.7, "end": 84.6, "start_frame": 71, "end_frame": 85},
    {"t": "t6", "step": 180, "start": 107.1, "end": 124.7, "start_frame": 107, "end_frame": 125},
    {"t": "t8", "step": 240, "start": 133.5, "end": 152.5, "start_frame": 133, "end_frame": 153},
    {"t": "t10", "step": 300, "start": 170.1, "end": 184.7, "start_frame": 170, "end_frame": 185},
]
TIMELINE_FRAMES = [0, 38, 76, 114, 152, 190]
FPS = 29.97


def crop_square(image: Image.Image, x: int, y: int) -> Image.Image:
    return image.crop((x + 1, y + 1, x + CELL - 1, y + CELL - 1)).resize((240, 240), Image.LANCZOS)


def extract_frames(video: Path, out_dir: Path) -> None:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    for i, frame in enumerate(TIMELINE_FRAMES, 1):
        dest = out_dir / f"select_ref_{i:02d}.jpg"
        subprocess.run(
            [
                ff, "-y", "-i", str(video),
                "-ss", f"{frame / FPS:.4f}",
                "-frames:v", "1",
                "-vf", "scale=320:240",
                "-q:v", "3",
                str(dest),
            ],
            check=True, capture_output=True,
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--viz", required=True, help="episode_0011_reference_viz.png")
    parser.add_argument("--video", required=True, help="WIN_20261025_19_19_38_Pro.mp4")
    parser.add_argument("--out", default=".", help="repository root")
    args = parser.parse_args()

    root = Path(args.out).resolve()
    img_dir = root / "assets/img"
    img_dir.mkdir(parents=True, exist_ok=True)

    viz = Image.open(args.viz).convert("RGB")
    if viz.size != (3394, 3294):
        raise SystemExit(f"unexpected composite size {viz.size}; expected (3394, 3294)")

    queries = []
    for i, query in enumerate(QUERIES, 1):
        x = COLUMNS[i - 1]
        obs = img_dir / f"select_obs_{i:02d}.jpg"
        start = img_dir / f"select_start_{i:02d}.jpg"
        end = img_dir / f"select_end_{i:02d}.jpg"
        crop_square(viz, x, ROW_OBS).save(obs, quality=86, optimize=True)
        crop_square(viz, x, ROW_START).save(start, quality=86, optimize=True)
        crop_square(viz, x, ROW_END).save(end, quality=86, optimize=True)
        queries.append({
            **query,
            "obs": f"assets/img/{obs.name}",
            "start_img": f"assets/img/{start.name}",
            "end_img": f"assets/img/{end.name}",
        })

    with tempfile.TemporaryDirectory() as td:
        extract_frames(Path(args.video), Path(td))
        for i in range(1, len(TIMELINE_FRAMES) + 1):
            src = Path(td) / f"select_ref_{i:02d}.jpg"
            dst = img_dir / src.name
            Image.open(src).convert("RGB").save(dst, quality=86, optimize=True)

    metadata = {
        "source": {
            "viz": Path(args.viz).name,
            "video": Path(args.video).name,
            "fps": FPS,
            "max_frame": max(TIMELINE_FRAMES),
        },
        "queries": queries,
        "timeline": [
            {"frame": frame, "image": f"assets/img/select_ref_{i:02d}.jpg"}
            for i, frame in enumerate(TIMELINE_FRAMES, 1)
        ],
    }
    (root / "assets/select.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf8")
    total = sum((root / q["obs"]).stat().st_size + (root / q["start_img"]).stat().st_size
                + (root / q["end_img"]).stat().st_size for q in queries)
    total += sum((root / t["image"]).stat().st_size for t in metadata["timeline"])
    print(f"{len(queries)} queries, {len(TIMELINE_FRAMES)} timeline frames, {total / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
