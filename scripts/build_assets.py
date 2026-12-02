"""Extract and transcode the LAC demo media from the source deck."""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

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

CRF_OVERRIDES = {"tower_lac": 28}


def _ffmpeg() -> str:
    return imageio_ffmpeg.get_ffmpeg_exe()


def _probe(path: Path) -> tuple[float, int | None, int | None]:
    result = subprocess.run(
        [_ffmpeg(), "-i", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    text = result.stderr
    match = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text)
    duration = (
        int(match.group(1)) * 3600 + int(match.group(2)) * 60 + float(match.group(3))
        if match else 0.0
    )
    video = re.search(r"Video: .*?(\d{2,5})x(\d{2,5})", text)
    width, height = (int(video.group(1)), int(video.group(2))) if video else (None, None)
    return duration, width, height


def probe_duration(path: Path) -> float:
    return _probe(path)[0]


def transcode(src: Path, dst: Path, crf: int = 27, duration: float | None = None) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    args = [
        _ffmpeg(), "-y", "-i", str(src),
        "-vf", r"scale=min(1280\,iw):-2",
        "-c:v", "libx264", "-crf", str(crf), "-preset", "slow",
        "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
    ]
    if duration is not None:
        args += ["-t", str(duration)]
    args.append(str(dst))
    subprocess.run(args, check=True, capture_output=True)
    return dst


def _write_jpeg(src: Path, dst: Path, quality: int) -> None:
    with Image.open(src) as image:
        rgb = image.convert("RGB")
        if rgb.width > 1280:
            rgb.thumbnail((1280, 1280))
        rgb.save(dst, "JPEG", quality=quality, optimize=True)


def build(pptx: Path, out: Path) -> dict:
    video_dir = out / "assets" / "video"
    image_dir = out / "assets" / "img"
    video_dir.mkdir(parents=True, exist_ok=True)
    image_dir.mkdir(parents=True, exist_ok=True)
    manifest = []

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        with zipfile.ZipFile(pptx) as archive:
            media = {name.split("/")[-1]: archive.read(name)
                     for name in archive.namelist()
                     if name.startswith("ppt/media/")}

        for source, semantic in VIDEO_MAP.items():
            src = td / source
            src.write_bytes(media[source + ".mp4"])
            dst = transcode(src, video_dir / f"{semantic}.mp4", crf=CRF_OVERRIDES.get(semantic, 27))
            duration, width, height = _probe(dst)
            manifest.append({
                "source": f"ppt/media/{source}.mp4",
                "output": dst.relative_to(out).as_posix(),
                "width": width, "height": height,
                "bytes": dst.stat().st_size, "duration": round(duration, 3),
            })

        for source, target in IMAGE_MAP.items():
            src = td / source
            src.write_bytes(media[source])
            dst = image_dir / target
            if target.endswith(".png"):
                shutil.copyfile(src, dst)
                with Image.open(dst) as image:
                    width, height = image.size
            else:
                _write_jpeg(src, dst, 88)
                with Image.open(dst) as image:
                    width, height = image.size
            manifest.append({
                "source": f"ppt/media/{source}",
                "output": dst.relative_to(out).as_posix(),
                "width": width, "height": height,
                "bytes": dst.stat().st_size, "duration": None,
            })

        for source, target in POSTER_MAP.items():
            src = td / source
            src.write_bytes(media[source])
            dst = image_dir / target
            _write_jpeg(src, dst, 82)
            with Image.open(dst) as image:
                width, height = image.size
            manifest.append({
                "source": f"ppt/media/{source}",
                "output": dst.relative_to(out).as_posix(),
                "width": width, "height": height,
                "bytes": dst.stat().st_size, "duration": None,
            })

    manifest_path = out / "assets" / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
    total = sum(item["bytes"] for item in manifest)
    return {"entries": len(manifest), "bytes": total, "manifest": str(manifest_path)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pptx", required=True, type=Path)
    parser.add_argument("--out", default=Path("."), type=Path)
    args = parser.parse_args()
    summary = build(args.pptx, args.out)
    print(f"{summary['entries']} assets, {summary['bytes'] / 1e6:.1f} MB -> {summary['manifest']}")


if __name__ == "__main__":
    main()
