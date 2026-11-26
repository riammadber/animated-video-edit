import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import preflight_gate as pg  # Expected RED failure before preflight_gate.py exists
import beginner_qa_probe as qp
import source_ingest as si


class TestPipelineTools(unittest.TestCase):
    def test_preflight_catches_large_silent_gap_and_audio_overrun(self) -> None:
        cues = [
            {"start_sec": 0.2, "end_sec": 5.0, "text": "প্রথম লাইন"},
            {"start_sec": 13.5, "end_sec": 21.0, "text": "৮.৫ সেকেন্ড পর দ্বিতীয় লাইন"},
        ]
        issues = pg.check_subtitle_cues(cues, audio_duration_sec=19.5, max_gap_sec=3.5)
        joined = "\n".join(issues)
        self.assertIn("gap", joined.lower())
        self.assertIn("exceeds audio", joined.lower())

    def test_preflight_catches_raw_bengali_with_consolas_and_bottom_overflow(self) -> None:
        bad_manim = '''
from manim import *
class BadScene(Scene):
    def construct(self):
        t = Text("ধাপ ১: বাংলা", font="Consolas", font_size=24)
        b = RoundedRectangle(width=8, height=1).move_to([0.0, -3.2, 0.0])
'''
        issues = pg.check_manim_source_safety(bad_manim, "bad_scene.py")
        joined = "\n".join(issues)
        self.assertIn("consolas", joined.lower())
        self.assertIn("safe_bottom", joined.lower())

    def test_preflight_catches_replacement_transform_green_indicate_and_missing_zwj(self) -> None:
        bad_manim = '''
from manim import *
class BadAnim(Scene):
    def construct(self):
        self.play(ReplacementTransform(banner_a, banner_b))
        self.play(Indicate(node_box[0], color=GREEN))
'''
        issues = pg.check_manim_source_safety(bad_manim, "bad_anim.py")
        joined = "\n".join(issues).lower()
        self.assertIn("replacementtransform", joined)
        self.assertIn("indicate", joined)

        tsx_issues = pg.check_bengali_typography('const title = "র্যান্ডম ওয়েট";', "Seg99.tsx")
        self.assertTrue(any("zwj" in i.lower() for i in tsx_issues))
        self.assertEqual(pg.check_bengali_typography('const title = "র\u200d্যান্ডম ওয়েট";', "Seg99.tsx"), [])

    def test_preflight_passes_clean_nana_theme_manim_source(self) -> None:
        good_manim = '''
from manim import *
from nana_theme import *
class GoodScene(Scene):
    def construct(self):
        t = safe_text("ধাপ ১: বাংলা ও English", font_size=24, max_width=9.0)
        b = make_formula_banner("loss = 0.0667", y=-2.05)
'''
        issues = pg.check_manim_source_safety(good_manim, "good_scene.py")
        self.assertEqual(issues, [])

    def test_preflight_checks_timeline_scene_continuity(self) -> None:
        ts_code = '''
export const SEG12_DURATION_SEC = 120.0;
export const SEG12_SCENES = {
  s1: { startSec: 0, endSec: 40.0 },
  s2: { startSec: 45.0, endSec: 120.0 },
};
'''
        issues = pg.check_timeline_scene_continuity(ts_code, audio_duration_sec=120.0)
        self.assertTrue(any("gap" in i.lower() or "continuity" in i.lower() for i in issues))

    def test_preflight_catches_pill_washout_long_hold_and_tsx_emoji(self) -> None:
        bad_manim = '''
from manim import *
class BadHold(Scene):
    def construct(self):
        clock.play_until(10.0, FadeIn(adam_pill))
        self.play(Indicate(adam_pill, color=PURPLE))
        clock.wait_until(15.2)
'''
        issues = pg.check_manim_source_safety(bad_manim, "bad_hold.py")
        joined = "\n".join(issues).lower()
        self.assertIn("indicate", joined)
        self.assertIn("visual freeze", joined)

        tsx_issues = pg.check_bengali_typography('const badge = <span>🐍 Python</span>;', "Thumbnail.tsx")
        self.assertTrue(any("emoji" in i.lower() for i in tsx_issues))

    def test_facts_ledger_catches_forbidden_continuity_mismatch_and_source_ingest_digest(self) -> None:
        ledger = {"forbidden_substrings": ["2 -> [4, 4] -> 1"]}
        issues = pg.check_facts_ledger_consistency(
            {"seg15_scenes.py": "txt = '2 -> [4, 4] -> 1 tiny network'"},
            ledger,
        )
        self.assertTrue(any("facts_ledger.json" in i for i in issues))
        self.assertEqual(
            pg.check_facts_ledger_consistency({"seg15_scenes.py": "txt = '3 -> [4, 4] -> 1'"}, ledger),
            [],
        )

        meta = {"filename": "demo.mp4", "duration_sec": 125.0, "width": 1920, "height": 1080, "fps": "30/1"}
        skel = si.build_facts_ledger_skeleton(meta)
        self.assertEqual(skel["source_video"], "demo.mp4")
        md = si.format_transcript_markdown(
            meta,
            {"detected_language": "en", "segments": [{"start": 12.5, "end": 16.0, "text": "Hello world"}]},
            ["frame_001.jpg"],
        )
        self.assertIn("[00:12 / 12.50s - 16.00s]", md)
        self.assertIn("Hello world", md)

    def test_qa_probe_parses_freeze_and_silence_warnings(self) -> None:
        sample_stderr = """
[Parsed_volumedetect_0 @ 0000] mean_volume: -19.8 dB
[Parsed_volumedetect_0 @ 0000] max_volume: -1.2 dB
[freezedetect @ 0000] lavfi.freezedetect.freeze_start: 49.75
[freezedetect @ 0000] lavfi.freezedetect.freeze_duration: 8.15
[freezedetect @ 0000] lavfi.freezedetect.freeze_end: 57.90
[silencedetect @ 0000] silence_start: 49.80
[silencedetect @ 0000] silence_end: 57.85 | silence_duration: 8.05
"""
        parsed = qp.parse_ffmpeg_analysis_stderr(sample_stderr)
        self.assertEqual(parsed["mean_volume"], "-19.8 dB")
        self.assertEqual(parsed["max_volume"], "-1.2 dB")
        self.assertEqual(len(parsed["freezes"]), 1)
        self.assertAlmostEqual(parsed["freezes"][0]["duration"], 8.15)
        self.assertEqual(len(parsed["silences"]), 1)
        self.assertAlmostEqual(parsed["silences"][0]["duration"], 8.05)


if __name__ == "__main__":
    unittest.main()
