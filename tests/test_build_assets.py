import os
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.build_assets import IMAGE_MAP, POSTER_MAP, VIDEO_MAP

DECK = Path(os.environ.get(
    "LAC_DECK",
    r"C:\Users\cxh17\Documents\Default Project\LAC_demo\LAC_demo_slides_1127.pptx",
))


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

    def test_tower_lac_uses_a_higher_crf_to_meet_budget(self):
        from scripts.build_assets import CRF_OVERRIDES

        self.assertEqual(CRF_OVERRIDES["tower_lac"], 28)


@unittest.skipUnless(DECK.exists(), "source deck not found; set LAC_DECK to a local .pptx")
class TestTranscode(unittest.TestCase):
    def test_two_second_clip_is_small_and_readable(self):
        from scripts.build_assets import probe_duration, transcode

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            with zipfile.ZipFile(DECK) as z:
                src = td / "media3.mp4"
                src.write_bytes(z.read("ppt/media/media3.mp4"))
            dst = transcode(src, td / "out.mp4", duration=2)
            self.assertTrue(dst.exists())
            self.assertLess(dst.stat().st_size, 2_000_000)
            self.assertLessEqual(probe_duration(dst), 2.5)
