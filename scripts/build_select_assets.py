"""Crop the SELECT timeline assets from the episode 5 reference visualization."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

# Grid measured on episode_0005_reference_viz.png (3702 x 2341).
COLUMNS = [300 + 339 * i for i in range(10)]
ROW_OBS = 290
ROW_START = 687
ROW_END = 1083
CELL = 320

QUERIES = [
    {"t": "t0", "step": 0, "start": 5.7, "end": 34.2, "start_frame": 6, "end_frame": 34},
    {"t": "t2", "step": 60, "start": 56.8, "end": 72.2, "start_frame": 57, "end_frame": 72},
    {"t": "t4", "step": 120, "start": 80.9, "end": 90.5, "start_frame": 81, "end_frame": 90},
    {"t": "t6", "step": 180, "start": 81.6, "end": 90.7, "start_frame": 82, "end_frame": 91},
    {"t": "t8", "step": 240, "start": 103.0, "end": 117.7, "start_frame": 103, "end_frame": 118},
    {"t": "t10", "step": 300, "start": 130.1, "end": 139.4, "start_frame": 130, "end_frame": 139},
    {"t": "t12", "step": 360, "start": 149.5, "end": 158.8, "start_frame": 150, "end_frame": 159},
    {"t": "t14", "step": 420, "start": 176.8, "end": 185.8, "start_frame": 177, "end_frame": 186},
    {"t": "t16", "step": 480, "start": 194.3, "end": 202.9, "start_frame": 194, "end_frame": 203},
    {"t": "t18", "step": 540, "start": 218.8, "end": 233.5, "start_frame": 219, "end_frame": 233},
]
TIMELINE_FRAMES = [0, 27, 53, 80, 107, 133, 160, 187, 213, 240]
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
    parser.add_argument("--viz", required=True, help="episode_0005_reference_viz.png")
    parser.add_argument("--video", required=True, help="reference_WIN_20261025_15_42_09_Pro.mp4")
    parser.add_argument("--out", default=".", help="repository root")
    args = parser.parse_args()

    root = Path(args.out).resolve()
    img_dir = root / "assets/img"
    img_dir.mkdir(parents=True, exist_ok=True)

    viz = Image.open(args.viz).convert("RGB")
    if viz.size != (3702, 2341):
        raise SystemExit(f"unexpected composite size {viz.size}; expected (3702, 2341)")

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
