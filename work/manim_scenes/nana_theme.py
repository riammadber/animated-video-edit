"""Shared Nana-style Manim theme, safe-zone constants, Bengali font guardrails,
and global-timestamp clock utilities.

Eliminates:
1. Bengali Unicode Tofu boxes (`[09A7]...`) caused by `Consolas` on Bengali text.
2. Checkmark symbol Tofu (`[2713]`) in `Consolas`.
3. Text overflowing panel/card boundaries via automatic `max_width` scaling.
4. Boilerplate repetition (~80 lines saved per scene file).
5. Mental global-to-local timestamp subtraction errors via `TimelineClock`.
"""

from __future__ import annotations

import re
from typing import Any

from manim import (
    BOLD,
    DOWN,
    NORMAL,
    RIGHT,
    UP,
    Arrow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Line,
    RoundedRectangle,
    Text,
    VGroup,
)

# --- Color Palette ---
BG_COLOR = "#0B1120"
PANEL_BG = "#111A2E"
SUB_BG = "#1E293B"
DARK_CODE_BG = "#0F172A"

CYAN = "#22D3EE"
GREEN = "#34D399"
AMBER = "#FBBF24"
PINK = "#F472B6"
PURPLE = "#A78BFA"
RED = "#F87171"
BLUE = "#60A5FA"

TEXT_WHITE = "#F8FAFC"
TEXT_MUTED = "#94A3B8"

# --- Remotion Overlay Safe Zones (16:9 Manim coords: x in [-7.11, 7.11], y in [-4.0, 4.0]) ---
# Top-left WhitePill occupies roughly y > 2.75, x < -2.0 on full-screen Manim scenes.
# Bottom SubtitleBar occupies roughly y < -2.65 across center.
SAFE_TOP_Y = 2.65
SAFE_BOTTOM_Y = -2.55
SAFE_MAX_WIDTH = 12.2

_BENGALI_RE = re.compile(r"[\u0980-\u09FF]")
_UNSAFE_CONSOLAS_GLYPHS = {
    "✓": "OK",
    "✔": "OK",
    "✗": "X",
    "✘": "X",
    "→": "->",
    "←": "<-",
    "⇒": "=>",
}


def has_bengali(text: str) -> bool:
    """Return True if `text` contains any Bengali Unicode characters."""
    return bool(_BENGALI_RE.search(text))


def pick_font(text: str, preferred: str = "Consolas") -> str:
    """Force `Nirmala UI` whenever Bengali characters appear so Tofu never renders."""
    if has_bengali(text):
        return "Nirmala UI"
    return preferred


def prepare_text_and_font(text: str, preferred: str = "Consolas") -> tuple[str, str]:
    """Return `(safe_string, safe_font)` preventing missing-glyph Tofu boxes."""
    chosen_font = pick_font(text, preferred)
    if chosen_font == "Consolas":
        cleaned = text
        for bad, repl in _UNSAFE_CONSOLAS_GLYPHS.items():
            if bad in cleaned:
                cleaned = cleaned.replace(bad, repl)
        return cleaned, chosen_font
    return text, chosen_font


def safe_text(
    text: str,
    *,
    font_size: int = 24,
    color: str = TEXT_WHITE,
    font: str = "Consolas",
    weight: Any = NORMAL,
    max_width: float | None = None,
) -> Text:
    """Create a Manim `Text` with automatic Bengali font guard and width clamping."""
    cleaned_text, resolved_font = prepare_text_and_font(text, font)
    mob = Text(
        cleaned_text,
        font=resolved_font,
        font_size=font_size,
        color=color,
        weight=weight,
    )
    if max_width is not None and max_width > 0 and mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


class TimelineClock:
    """Synchronizes Manim animations directly to global Whisper audio timestamps.

    Example:
        clock = TimelineClock(self, start_sec=37.35)
        clock.play_until(42.10, FadeIn(card), run_time=0.8)
        clock.wait_until(108.70)
    """

    def __init__(self, scene: Any, start_sec: float = 0.0) -> None:
        self._scene = scene
        self._start_sec = float(start_sec)
        self._local_t = 0.0

    @property
    def local_time(self) -> float:
        return self._local_t

    @property
    def global_time(self) -> float:
        return self._start_sec + self._local_t

    def _to_local(self, target_sec: float) -> float:
        # Accepts global timestamps (>= start_sec) or local timestamps if start_sec == 0
        return target_sec - self._start_sec

    def wait_until(self, target_sec: float) -> None:
        target_local = self._to_local(target_sec)
        dt = target_local - self._local_t
        if dt > 0.02:
            self._scene.wait(round(dt, 4))
            self._local_t = target_local

    def play_until(self, target_sec: float, *anims: Any, run_time: float = 0.75) -> None:
        target_local = self._to_local(target_sec)
        dt = target_local - self._local_t
        if dt > run_time + 0.02:
            wait_dt = dt - run_time
            self._scene.wait(round(wait_dt, 4))
            self._local_t += wait_dt
        actual_rt = max(0.2, min(run_time, max(0.2, target_local - self._local_t)))
        self._scene.play(*anims, run_time=round(actual_rt, 4))
        self._local_t += actual_rt


class BeatSequencer(TimelineClock):
    """Declarative Manim rhythm helper enforcing ghost-free swaps and safe pill highlights."""

    def swap(
        self,
        target_sec: float,
        old_mob: Any,
        new_mob: Any,
        *,
        out_rt: float = 0.35,
        in_rt: float = 0.45,
    ) -> None:
        """Strictly finish `FadeOut(old_mob)` BEFORE starting `FadeIn(new_mob)` (zero overlap)."""
        self.play_until(target_sec, FadeOut(old_mob), run_time=out_rt)
        self.play_until(target_sec + in_rt, FadeIn(new_mob), run_time=in_rt)

    def highlight_pill(
        self,
        target_sec: float,
        pill: VGroup,
        *,
        color: str = AMBER,
        run_time: float = 0.7,
    ) -> None:
        """Outline `pill[0]` with `Circumscribe` so filled text contrast never washes out."""
        border_target = pill[0] if hasattr(pill, "__getitem__") else pill
        self.play_until(target_sec, Circumscribe(border_target, color=color), run_time=run_time)


def make_pill(
    label: str,
    color: str = CYAN,
    *,
    width: float = 2.5,
    height: float = 0.56,
    font_size: int = 21,
) -> VGroup:
    """Compact neon-bordered pill badge."""
    box = RoundedRectangle(
        corner_radius=0.12,
        width=width,
        height=height,
        fill_color=PANEL_BG,
        fill_opacity=0.96,
        stroke_color=color,
        stroke_width=2.2,
    )
    txt = safe_text(
        label,
        font_size=font_size,
        color=color,
        weight=BOLD,
        max_width=width - 0.28,
    ).move_to(box)
    return VGroup(box, txt)


def make_spotlight_card(
    header_text: str,
    *,
    accent_color: str = CYAN,
    width: float = 10.4,
    height: float = 4.3,
    center: list[float] | None = None,
) -> VGroup:
    """Signature dark spotlight card with top accent header bar."""
    pos = center if center is not None else [0.0, -0.45, 0.0]
    card = RoundedRectangle(
        corner_radius=0.2,
        width=width,
        height=height,
        fill_color=PANEL_BG,
        fill_opacity=0.98,
        stroke_color=accent_color,
        stroke_width=2.8,
    ).move_to(pos)
    hdr_y = pos[1] + (height / 2.0) - 0.56
    hdr_bar = RoundedRectangle(
        corner_radius=0.12,
        width=width - 0.7,
        height=0.66,
        fill_color=SUB_BG,
        fill_opacity=1.0,
        stroke_color=accent_color,
        stroke_width=1.8,
    ).move_to([pos[0], hdr_y, 0.0])
    hdr_txt = safe_text(
        header_text,
        font_size=25,
        color=accent_color,
        weight=BOLD,
        max_width=width - 1.1,
    ).move_to(hdr_bar)
    return VGroup(card, hdr_bar, hdr_txt)


def make_value_node(
    label: str,
    *,
    data: float,
    grad: float | None = None,
    accent: str = CYAN,
    width: float = 2.65,
    height: float = 1.05,
) -> VGroup:
    """Karpathy micrograd `[ label | data ] / [ grad ]` two-row node box.

    Returned VGroup indexing:
      node[0] = outer box
      node[1] = divider line
      node[2] = top label|data text
      node[3] = bottom grad text (easy to Transform/Indicate inside the node!)
    """
    box = RoundedRectangle(
        corner_radius=0.14,
        width=width,
        height=height,
        fill_color=PANEL_BG,
        fill_opacity=0.98,
        stroke_color=accent,
        stroke_width=2.4,
    )
    divider = Line(
        box.get_left() + RIGHT * 0.08,
        box.get_right() - RIGHT * 0.08,
        stroke_color=SUB_BG,
        stroke_width=1.6,
    ).move_to(box.get_center())

    top_str = f"{label} | data {data:.4f}" if abs(data) < 10 and data != round(data, 1) else f"{label} | data {data:.2f}"
    top_txt = safe_text(
        top_str,
        font_size=18,
        color=TEXT_WHITE,
        weight=BOLD,
        max_width=width - 0.24,
    ).move_to(box.get_center() + UP * (height * 0.24))

    grad_str = f"grad {grad:.4f}" if grad is not None else "grad --"
    grad_color = GREEN if grad is not None else TEXT_MUTED
    bot_txt = safe_text(
        grad_str,
        font_size=18,
        color=grad_color,
        weight=BOLD,
        max_width=width - 0.24,
    ).move_to(box.get_center() + DOWN * (height * 0.24))

    return VGroup(box, divider, top_txt, bot_txt)


def make_formula_banner(
    text: str,
    *,
    stroke_color: str = AMBER,
    text_color: str = TEXT_WHITE,
    width: float = 10.6,
    height: float = 0.86,
    font_size: int = 24,
    y: float = -2.05,
) -> VGroup:
    """Bottom-safe formula/takeaway banner guaranteed above SubtitleBar (`y >= -2.55`)."""
    clamped_y = max(SAFE_BOTTOM_Y + height / 2.0, y)
    box = RoundedRectangle(
        corner_radius=0.14,
        width=width,
        height=height,
        fill_color=DARK_CODE_BG,
        fill_opacity=0.98,
        stroke_color=stroke_color,
        stroke_width=2.3,
    ).move_to([0.0, clamped_y, 0.0])
    txt = safe_text(
        text,
        font_size=font_size,
        color=text_color,
        weight=BOLD,
        max_width=width - 0.45,
    ).move_to(box)
    return VGroup(box, txt)


def connect_nodes(src: VGroup, dst: VGroup, *, color: str = TEXT_MUTED) -> Arrow:
    """Clean directed arrow connecting two graph nodes/circles."""
    return Arrow(
        src.get_right(),
        dst.get_left(),
        buff=0.08,
        stroke_width=2.6,
        max_tip_length_to_length_ratio=0.16,
        color=color,
    )
