import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "work" / "manim_scenes"))

import nana_theme as nt  # Expected to fail in RED phase before implementation


class TestNanaTheme(unittest.TestCase):
    def test_detects_bengali_unicode_and_forces_nirmala_ui(self) -> None:
        self.assertTrue(nt.has_bengali("ধাপ ১: o.grad = 1.0"))
        self.assertFalse(nt.has_bengali("self.grad += out.grad"))
        self.assertEqual(nt.pick_font("ধাপ ১: o.grad = 1.0", preferred="Consolas"), "Nirmala UI")
        self.assertEqual(nt.pick_font("self.grad += out.grad", preferred="Consolas"), "Consolas")

    def test_sanitizes_unsupported_consolas_checkmarks(self) -> None:
        cleaned, chosen_font = nt.prepare_text_and_font("n.grad = 0.5 ✓", preferred="Consolas")
        self.assertNotEqual(chosen_font, "Consolas_with_tofu")
        # Either font upgrades to Nirmala UI/Segoe UI or glyph is replaced cleanly
        self.assertTrue("✓" not in cleaned or chosen_font != "Consolas")

    def test_safe_text_clamps_overflowing_width(self) -> None:
        long_str = "ধাপ ২ (tanh ডেরিভেটিভ): do / dn = 1 - tanh^2(n) = 1 - o.data^2 = 0.5000"
        mob = nt.safe_text(long_str, font_size=28, font="Consolas", max_width=8.5)
        self.assertLessEqual(mob.width, 8.51)

    def test_make_graph_node_and_spotlight_card_stay_within_safe_bounds(self) -> None:
        node = nt.make_value_node("w1", data=-3.0, grad=1.0, accent=nt.CYAN)
        self.assertLessEqual(node.width, 3.2)
        card = nt.make_spotlight_card("1 / 4 : exp()", accent_color=nt.CYAN, width=10.2, height=4.2)
        self.assertAlmostEqual(card[0].width, 10.2, places=1)

    def test_timeline_clock_supports_global_offset_math(self) -> None:
        class DummyScene:
            def __init__(self) -> None:
                self.waits: list[float] = []
                self.plays: list[float] = []

            def wait(self, dt: float) -> None:
                self.waits.append(round(dt, 3))

            def play(self, *_anims: object, run_time: float = 1.0) -> None:
                self.plays.append(round(run_time, 3))

        dummy = DummyScene()
        clock = nt.TimelineClock(dummy, start_sec=100.0)
        clock.play_until(102.0, "anim1", run_time=0.8)
        self.assertEqual(dummy.waits, [1.2])
        self.assertEqual(dummy.plays, [0.8])
        clock.wait_until(105.5)
        self.assertEqual(dummy.waits[-1], 3.5)

    def test_beat_sequencer_swaps_sequentially_and_circumscribes_pills(self) -> None:
        from manim import Circumscribe, FadeIn, FadeOut

        class DummyScene:
            def __init__(self) -> None:
                self.waits: list[float] = []
                self.played_types: list[str] = []

            def wait(self, dt: float) -> None:
                self.waits.append(round(dt, 3))

            def play(self, *anims: object, run_time: float = 1.0) -> None:
                self.played_types.extend(type(a).__name__ for a in anims)

        dummy = DummyScene()
        seq = nt.BeatSequencer(dummy, start_sec=50.0)
        pill_a = nt.make_pill("Before", color=nt.CYAN)
        pill_b = nt.make_pill("After", color=nt.AMBER)
        seq.swap(51.0, pill_a, pill_b, out_rt=0.35, in_rt=0.45)
        seq.highlight_pill(52.5, pill_b)
        self.assertEqual(
            dummy.played_types,
            [FadeOut.__name__, FadeIn.__name__, Circumscribe.__name__],
        )


if __name__ == "__main__":
    unittest.main()
