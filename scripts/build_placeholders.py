"""Generate placeholder slates for the real-robot video gallery.

Every clip is a 2-second 1280x720 H.264 slate naming its experiment group,
task, and method, so a placeholder can never be mistaken for a real rollout.
"""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG = "#FBFAF8"
INK = "#0F172A"
MUTED = "#64748B"
LINE = "#E7E5E4"
LAC = "#1D4ED8"
ZERO = "#B45309"
METHOD_COLOR = {"lac": LAC, "zero": ZERO}
METHOD_LABEL = {"lac": "LAC", "zero": "Zero-WAM"}

GROUPS = [
    ("standard", "Standard", "Four seen tasks with the original objects and tabletop."),
    ("unseen-object", "Unseen objects", "Held-out object instances for the same four tasks."),
    ("unseen-background", "Unseen backgrounds", "Same tasks and objects, with the tablecloth replaced."),
    ("new-task", "New tasks", "Tasks held out from post-training."),
]
TASKS = [
    ("tube", "Tube transfer"),
    ("tray", "Tray arrangement"),
    ("drawer", "Drawer storage"),
    ("tower", "Tower building"),
]
NEW_TASKS = [(f"task-{i}", f"New task {i}") for i in range(1, 5)]
METHODS = ["lac", "zero"]

FONT_DIR = Path(r"C:\Windows\Fonts")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONT_DIR / name
    return ImageFont.truetype(str(path), size)


def tracked(draw: ImageDraw.ImageDraw, xy, text: str, fnt, fill: str, tracking: int) -> int:
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def slate(group_label: str, task_label: str, method: str) -> Image.Image:
    color = METHOD_COLOR[method]
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 12], fill=color)
    tracked(draw, (80, 62), "REAL-ROBOT DEMO", font("arialbd.ttf", 22), MUTED, 4)
    draw.text((80, 104), group_label, font=font("arialbd.ttf", 44), fill=INK)
    draw.text((80, 270), task_label, font=font("arialbd.ttf", 82), fill=INK)

    pill_font = font("arialbd.ttf", 32)
    label = METHOD_LABEL[method]
    tw = draw.textlength(label, font=pill_font)
    pill = [80, 398, 80 + tw + 64, 464]
    draw.rounded_rectangle(pill, radius=33, fill=color)
    draw.text((112, 414), label, font=pill_font, fill="#FFFFFF")

    badge_font = font("arialbd.ttf", 22)
    badge = "PLACEHOLDER"
    bw = sum(draw.textlength(ch, font=badge_font) + 4 for ch in badge)
    tracked(draw, (W - 80 - bw, 62), badge, badge_font, color, 4)

    cx, cy = 1010, 390
    draw.ellipse([cx - 118, cy - 118, cx + 118, cy + 118], outline=LINE, width=3)
    draw.polygon([(cx - 28, cy - 48), (cx - 28, cy + 48), (cx + 52, cy)], fill="#CBD5E1")

    return img


def encode(png: Path, dst: Path) -> None:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [
            ff, "-y", "-loop", "1", "-i", str(png), "-t", "2", "-r", "30",
            "-c:v", "libx264", "-crf", "28", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(dst),
        ],
        check=True, capture_output=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=".", help="repository root")
    args = parser.parse_args()
    root = Path(args.out).resolve()
    (root / "assets/video").mkdir(parents=True, exist_ok=True)
    (root / "assets/img").mkdir(parents=True, exist_ok=True)

    entries = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for group, group_label, note in GROUPS:
            tasks = TASKS if group != "new-task" else NEW_TASKS
            for task, task_label in tasks:
                for method in METHODS:
                    stem = f"ph_{group}_{task}_{method}"
                    img = slate(group_label, task_label, method)
                    png = td / f"{stem}.png"
                    img.save(png)
                    poster = root / "assets/img" / f"{stem}.jpg"
                    img.save(poster, quality=86, optimize=True)
                    video = root / "assets/video" / f"{stem}.mp4"
                    encode(png, video)
                    entries.append({
                        "group": group,
                        "group_label": group_label,
                        "group_note": note,
                        "task": task,
                        "task_label": task_label,
                        "method": method,
                        "method_label": METHOD_LABEL[method],
                        "caption": f"{group_label} · {task_label} · {METHOD_LABEL[method]}",
                        "video": f"assets/video/{stem}.mp4",
                        "poster": f"assets/img/{stem}.jpg",
                    })

    manifest = root / "assets/placeholders.json"
    manifest.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf8")
    total = sum((root / e["video"]).stat().st_size for e in entries)
    print(f"{len(entries)} placeholders, {total / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
