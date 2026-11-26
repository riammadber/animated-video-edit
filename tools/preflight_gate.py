"""Zero-token deterministic pre-render gate for Remotion + Manim segments.

Catches 80%+ of historical v1 QA failures in < 5 seconds BEFORE rendering full MP4s:
- Subtitle silent gaps (> max_gap_sec), overlaps, or audio duration overruns
- Scene continuity gaps/overlaps in `segXXTimeline.ts`
- Raw `Text(..., font="Consolas")` with Bengali Unicode (Tofu bug)
- Manim elements placed below `SAFE_BOTTOM_Y` (`y < -2.75`) colliding with SubtitleBar
- Optional `tsc --noEmit` across `studio/`
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

BENGALI_RE = re.compile(r"[\u0980-\u09FF]")
SUBTITLE_CUE_RE = re.compile(
    r"startSec:\s*([0-9.]+)\s*,\s*endSec:\s*([0-9.]+)\s*,\s*text:\s*\"([^\"]*)\"",
    re.MULTILINE,
)
SCENE_ENTRY_RE = re.compile(
    r"(\w+)\s*:\s*\{\s*startSec:\s*([0-9.]+)\s*,\s*endSec:\s*([0-9.]+)\s*\}",
    re.MULTILINE,
)
DURATION_CONST_RE = re.compile(r"DURATION_SEC\s*=\s*([0-9.]+)")
RAW_TEXT_CALL_RE = re.compile(r"\bText\s*\(([^)]{0,320})\)", re.DOTALL)
MOVE_TO_Y_RE = re.compile(r"move_to\s*\(\s*\[\s*[-0-9.]+\s*,\s*(-[0-9.]+)\s*,")


def probe_audio_duration(audio_path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    data = json.loads(res.stdout or "{}")
    return float(data.get("format", {}).get("duration") or 0.0)


def parse_cues_from_ts(ts_text: str) -> list[dict[str, Any]]:
    return [
        {
            "start_sec": float(m.group(1)),
            "end_sec": float(m.group(2)),
            "text": m.group(3),
        }
        for m in SUBTITLE_CUE_RE.finditer(ts_text)
    ]


def check_subtitle_cues(
    cues: list[dict[str, Any]],
    audio_duration_sec: float,
    max_gap_sec: float = 3.8,
) -> list[str]:
    issues: list[str] = []
    if not cues:
        return ["No subtitle cues found in timeline TS file."]

    if cues[0]["start_sec"] > max_gap_sec:
        issues.append(
            f"Leading subtitle gap {cues[0]['start_sec']:.2f}s > {max_gap_sec:.2f}s."
        )

    for i, cue in enumerate(cues):
        s, e, txt = cue["start_sec"], cue["end_sec"], cue["text"].strip()
        if not txt:
            issues.append(f"Cue #{i + 1} has empty text.")
        if e <= s:
            issues.append(f"Cue #{i + 1} has endSec ({e}) <= startSec ({s}).")
        if audio_duration_sec > 0 and e > audio_duration_sec + 0.5:
            issues.append(
                f"Cue #{i + 1} endSec ({e:.2f}s) exceeds audio duration ({audio_duration_sec:.2f}s)."
            )
        if i > 0:
            prev_e = cues[i - 1]["end_sec"]
            gap = s - prev_e
            if gap > max_gap_sec:
                issues.append(
                    f"Silent subtitle gap of {gap:.2f}s between {prev_e:.2f}s and {s:.2f}s (> {max_gap_sec:.2f}s)."
                )
            if gap < -0.06:
                issues.append(
                    f"Overlapping subtitles between cue #{i} ({prev_e:.2f}s) and #{i + 1} ({s:.2f}s)."
                )

    tail_gap = audio_duration_sec - cues[-1]["end_sec"]
    if audio_duration_sec > 0 and tail_gap > max_gap_sec + 1.5:
        issues.append(
            f"Trailing dead-air gap of {tail_gap:.2f}s at segment end ({cues[-1]['end_sec']:.2f}s -> {audio_duration_sec:.2f}s)."
        )
    return issues


def check_timeline_scene_continuity(
    ts_text: str,
    audio_duration_sec: float = 0.0,
) -> list[str]:
    issues: list[str] = []
    dur_m = DURATION_CONST_RE.search(ts_text)
    declared_dur = float(dur_m.group(1)) if dur_m else 0.0

    if audio_duration_sec > 0 and declared_dur > 0:
        if abs(declared_dur - audio_duration_sec) > 1.5:
            issues.append(
                f"Declared DURATION_SEC ({declared_dur:.2f}s) differs from audio ({audio_duration_sec:.2f}s) by > 1.5s."
            )

    scenes = [
        (m.group(1), float(m.group(2)), float(m.group(3)))
        for m in SCENE_ENTRY_RE.finditer(ts_text)
    ]
    if not scenes:
        return issues

    if abs(scenes[0][1] - 0.0) > 0.05:
        issues.append(f"First scene '{scenes[0][0]}' starts at {scenes[0][1]}s instead of 0.")

    for idx in range(1, len(scenes)):
        prev_name, _, prev_end = scenes[idx - 1]
        curr_name, curr_start, curr_end = scenes[idx]
        if curr_end <= curr_start:
            issues.append(f"Scene '{curr_name}' has invalid duration ({curr_start} -> {curr_end}).")
        if abs(curr_start - prev_end) > 0.06:
            issues.append(
                f"Scene continuity gap/overlap between '{prev_name}' (end {prev_end}) and '{curr_name}' (start {curr_start})."
            )

    if declared_dur > 0 and abs(scenes[-1][2] - declared_dur) > 0.15:
        issues.append(
            f"Last scene '{scenes[-1][0]}' endSec ({scenes[-1][2]}) != DURATION_SEC ({declared_dur})."
        )
    return issues


def check_manim_source_safety(py_source: str, filename: str = "<manim>") -> list[str]:
    issues: list[str] = []
    for m in RAW_TEXT_CALL_RE.finditer(py_source):
        call_args = m.group(1)
        if BENGALI_RE.search(call_args) and "Consolas" in call_args:
            issues.append(
                f"{filename}: Raw `Text(...)` uses `Consolas` with Bengali Unicode (causes Tofu!). Use `safe_text(...)` from `nana_theme`."
            )
        if any(g in call_args for g in ("✓", "✔", "✗", "✘")) and "Consolas" in call_args:
            issues.append(
                f"{filename}: Raw `Text(...)` uses unsafe checkmark glyph with `Consolas`. Use `safe_text(...)`."
            )

    for m in MOVE_TO_Y_RE.finditer(py_source):
        y_val = float(m.group(1))
        if y_val < -2.75:
            issues.append(
                f"{filename}: Element moved to y={y_val} (< SAFE_BOTTOM_Y -2.55), risking collision with Remotion SubtitleBar."
            )

    if re.search(r"\bReplacementTransform\s*\(", py_source):
        issues.append(
            f"{filename}: Avoid `ReplacementTransform(...)` on text/banners (causes garbled character morphing); use `FadeOut` + `FadeIn`."
        )
    if re.search(
        r"\bIndicate\s*\(\s*[A-Za-z_]\w*(?:pill|card|box|banner|panel)\w*\s*,\s*color\s*=\s*(?:GREEN|PURPLE|BLUE|CYAN)",
        py_source,
        re.IGNORECASE,
    ) or re.search(r"\bIndicate\s*\([^\n)]*color\s*=\s*GREEN", py_source):
        issues.append(
            f"{filename}: Avoid `Indicate(..., color=GREEN/PURPLE/BLUE/CYAN)` on whole container boxes/pills (washes out dark fills or text contrast); use `Circumscribe(...)` or `Indicate(text_submob, color=AMBER)`."
        )

    # Detect > 4.4s static Manim stretches where neither play/play_until/wait animations intervene.
    clock_events = list(
        re.finditer(r"clock\.(wait_until|play_until)\s*\(\s*([0-9.]+)", py_source)
    )
    for idx in range(1, len(clock_events)):
        prev_kind, prev_t = clock_events[idx - 1].group(1), float(clock_events[idx - 1].group(2))
        curr_kind, curr_t = clock_events[idx].group(1), float(clock_events[idx].group(2))
        if curr_kind == "wait_until" and (curr_t - prev_t) > 4.4:
            issues.append(
                f"{filename}: Potential Visual Freeze ({curr_t - prev_t:.2f}s static hold from {prev_kind}({prev_t:.2f}) to wait_until({curr_t:.2f})). Add an accent/pulse/highlight every <= 3.8s."
            )
    return issues


EMOJI_GLYPH_RE = re.compile(r"[\U0001F300-\U0001FAFF\u26A1]")


def check_bengali_typography(source_text: str, filename: str = "<tsx>") -> list[str]:
    """Catch common Bengali conjunct issues and Chromium missing-emoji glyphs in TSX."""
    issues: list[str] = []
    if "র্যান্ডম" in source_text:
        issues.append(
            f"{filename}: Found `র্যান্ডম` without U+200D ZWJ (renders broken `র্্যান্ডম`); replace with `র\\u200D্যান্ডম`."
        )
    if filename.endswith("Thumbnail.tsx") and EMOJI_GLYPH_RE.search(source_text):
        issues.append(
            f"{filename}: Found raw Unicode emoji in TSX (can render broken fallback glyph in headless Chromium); replace with crisp inline `<svg>` icon."
        )
    return issues


def check_facts_ledger_consistency(
    texts_by_file: dict[str, str],
    ledger: dict[str, Any],
) -> list[str]:
    """Enforce cross-segment constants and catch forbidden contradictory snippets."""
    issues: list[str] = []
    forbidden = ledger.get("forbidden_substrings") or []
    for fname, body in texts_by_file.items():
        for bad in forbidden:
            if bad and bad in body:
                issues.append(
                    f"{fname}: Contains forbidden continuity mismatch `{bad}` from facts_ledger.json."
                )
    return issues


def validate_segment(
    root: Path,
    seg_num: int,
    max_gap_sec: float = 4.2,
    ledger: dict[str, Any] | None = None,
) -> list[str]:
    issues: list[str] = []
    audio_file = root / "studio" / "public" / "audio" / f"voice_{seg_num:02d}.mp3"
    timeline_file = root / "studio" / "src" / "data" / f"seg{seg_num:02d}Timeline.ts"
    comp_file = root / "studio" / "src" / "compositions" / f"Seg{seg_num:02d}.tsx"
    texts_by_file: dict[str, str] = {}

    if not audio_file.exists():
        issues.append(f"Missing audio file: {audio_file}")
        audio_dur = 0.0
    else:
        audio_dur = probe_audio_duration(audio_file)

    if not timeline_file.exists():
        issues.append(f"Missing timeline file: {timeline_file}")
    else:
        ts_text = timeline_file.read_text(encoding="utf-8")
        texts_by_file[timeline_file.name] = ts_text
        cues = parse_cues_from_ts(ts_text)
        issues.extend(check_subtitle_cues(cues, audio_dur, max_gap_sec=max_gap_sec))
        issues.extend(check_timeline_scene_continuity(ts_text, audio_dur))
        issues.extend(check_bengali_typography(ts_text, timeline_file.name))

    if not comp_file.exists():
        issues.append(f"Missing composition file: {comp_file}")
    else:
        comp_text = comp_file.read_text(encoding="utf-8")
        texts_by_file[comp_file.name] = comp_text
        issues.extend(check_bengali_typography(comp_text, comp_file.name))

    manim_dir = root / "work" / "manim_scenes"
    for py_file in sorted(manim_dir.glob(f"seg{seg_num:02d}*.py")):
        py_text = py_file.read_text(encoding="utf-8")
        texts_by_file[py_file.name] = py_text
        issues.extend(check_manim_source_safety(py_text, py_file.name))

    if ledger:
        issues.extend(check_facts_ledger_consistency(texts_by_file, ledger))

    return issues


def main() -> None:
    parser = argparse.ArgumentParser(description="Run fast deterministic preflight checks on segments.")
    parser.add_argument("--segments", nargs="+", type=int, required=True, help="Segment numbers e.g. 12 13 14 15")
    parser.add_argument("--max-gap", type=float, default=4.2, help="Max allowed silent subtitle gap (sec)")
    parser.add_argument("--typecheck", action="store_true", help="Also run `npx tsc --noEmit` in studio/")
    parser.add_argument("--facts-ledger", default=None, help="Optional path to facts_ledger.json")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    ledger_path = Path(args.facts_ledger) if args.facts_ledger else (root / "work" / "specs" / "facts_ledger.json")
    ledger: dict[str, Any] | None = (
        json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.exists() else None
    )
    all_ok = True

    if args.typecheck:
        res = subprocess.run(
            ["npx.cmd" if sys.platform == "win32" else "npx", "tsc", "--noEmit"],
            cwd=str(root / "studio"),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if res.returncode != 0:
            all_ok = False
            print("[FAIL] TypeScript check failed:\n" + res.stdout + res.stderr)
        else:
            print("[PASS] studio TypeScript check (`tsc --noEmit`) clean.")

    for seg in args.segments:
        seg_issues = validate_segment(root, seg, max_gap_sec=args.max_gap, ledger=ledger)
        if seg_issues:
            all_ok = False
            print(f"[FAIL] Segment {seg:02d} ({len(seg_issues)} issue(s)):")
            for item in seg_issues:
                print(f"  - {item}")
        else:
            print(f"[PASS] Segment {seg:02d} preflight clean.")

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
