"""Transcode the real Standard-group robot and human clips for the gallery.

Robot clips are shown at 2x speed, matching the demo deck. Human clips stay
in real time. Every output is silent H.264 with faststart; posters are taken
one second into the encoded clip.
"""

import argparse
import subprocess
from pathlib import Path

import imageio_ffmpeg

ROBOT_CLIPS = {
    "tube": ("lawam_transfer_tube.mp4", "zerowam_transfer_tube.mp4"),
    "tray": ("lawam_arrange_tray.mp4", "zerowam_arrange_tray.mp4"),
    "drawer": ("lawam_drawer.mp4", "zerowam_drawer.mp4"),
    "tower": ("lawam_build_tower.mp4", "zerowam_build_tower.mp4"),
}

# One complete demonstration per task, from the first standard variant.
HUMAN_CLIPS = {
    "tube": r"4\4-1\WIN_20261025_19_03_36_Pro.mp4",
    "tray": r"1\1-1\WIN_20261023_18_01_39_Pro.mp4",
    "drawer": r"3\3-1\WIN_20261025_15_40_16_Pro.mp4",
    "tower": r"2\2-1\WIN_20261023_18_45_46_Pro.mp4",
}


def transcode(src: Path, dst: Path, speed: float, kind: str) -> None:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    filters = []
    if speed != 1.0:
        filters.append(f"setpts=PTS/{speed:g}")
    filters.append("fps=30")
    if kind == "human":
        filters.append("scale=960:-2")
        crf = "27"
    else:
        # The gallery panel is under 500 px wide, so 960x540 is already 2x.
        filters.append("scale=960:540:force_original_aspect_ratio=decrease")
        filters.append("pad=960:540:(ow-iw)/2:(oh-ih)/2")
        crf = "28"
    subprocess.run(
        [
            ff, "-y", "-i", str(src),
            "-vf", ",".join(filters),
            "-c:v", "libx264", "-crf", crf, "-preset", "slow",
            "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
            str(dst),
        ],
        check=True, capture_output=True,
    )


def poster(src: Path, dst: Path) -> None:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [
            ff, "-y", "-ss", "1", "-i", str(src),
            "-frames:v", "1", "-q:v", "3", str(dst),
        ],
        check=True, capture_output=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--robot-dir", required=True,
                        help=r"C:\Users\<you>\Pictures\新建文件夹")
    parser.add_argument("--human-dir", required=True,
                        help=r"C:\Users\<you>\Pictures\Camera Roll")
    parser.add_argument("--out", default=".", help="repository root")
    args = parser.parse_args()

    root = Path(args.out).resolve()
    robot_dir = Path(args.robot_dir)
    human_dir = Path(args.human_dir)
    video_dir = root / "assets/video"
    img_dir = root / "assets/img"
    video_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    total = 0
    for task, (lac, zero) in ROBOT_CLIPS.items():
        human_src = human_dir / HUMAN_CLIPS[task]
        if not human_src.is_file():
            raise SystemExit(f"missing human clip: {human_src}")
        outputs = [
            ("human", human_src, 1.0),
            ("lac", robot_dir / lac, 2.0),
            ("zero", robot_dir / zero, 2.0),
        ]
        for method, src, speed in outputs:
            if not src.is_file():
                raise SystemExit(f"missing source clip: {src}")
            stem = f"standard_{task}_{method}"
            video = video_dir / f"{stem}.mp4"
            image = img_dir / f"{stem}.jpg"
            transcode(src, video, speed, method)
            poster(video, image)
            size = video.stat().st_size
            total += size
            print(f"{stem}: {size / 1e6:.2f} MB")
    print(f"12 clips, {total / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
