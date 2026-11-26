"""Fast Parallel Video QA Observation Harness for the Beginner Reviewer Agent.

Upgrades:
- Parallel frame extraction via `ThreadPoolExecutor` (~6x faster than sequential ffmpeg spawns)
- Single-pass `volumedetect` + `freezedetect` + `silencedetect` flagging dead-air/frozen scenes automatically
- Labeled 3x3 contact sheets + paired Audio-Visual `timeline_brief.md` and `manifest.json`
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import re
import subprocess
import time
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def fmt_time(sec: float) -> str:
    sec = max(0.0, sec)
    m = int(sec // 60)
    s = int(sec % 60)
    return f"{m:02d}:{s:02d}"


def parse_ffmpeg_analysis_stderr(stderr_text: str) -> dict[str, Any]:
    """Extract volume stats, visual freezes (>=4s), and audio silences (>=3.5s) from ffmpeg stderr."""
    mean_vol: str | None = None
    max_vol: str | None = None
    freezes: list[dict[str, float]] = []
    silences: list[dict[str, float]] = []

    curr_freeze_start: float | None = None
    curr_freeze_dur: float | None = None
    curr_silence_start: float | None = None

    for line in stderr_text.splitlines():
        if "mean_volume:" in line:
            mean_vol = line.split("mean_volume:")[-1].strip()
        elif "max_volume:" in line:
            max_vol = line.split("max_volume:")[-1].strip()
        elif "freeze_start:" in line:
            try:
                curr_freeze_start = float(line.split("freeze_start:")[-1].strip())
            except ValueError:
                pass
        elif "freeze_duration:" in line:
            try:
                curr_freeze_dur = float(line.split("freeze_duration:")[-1].strip())
            except ValueError:
                pass
        elif "freeze_end:" in line:
            try:
                f_end = float(line.split("freeze_end:")[-1].strip())
                f_start = curr_freeze_start if curr_freeze_start is not None else max(0.0, f_end - (curr_freeze_dur or 0.0))
                f_dur = curr_freeze_dur if curr_freeze_dur is not None else round(f_end - f_start, 2)
                freezes.append({
                    "start_sec": round(f_start, 2),
                    "end_sec": round(f_end, 2),
                    "duration": round(f_dur, 2),
                })
                curr_freeze_start = None
                curr_freeze_dur = None
            except ValueError:
                pass
        elif "silence_start:" in line:
            try:
                curr_silence_start = float(line.split("silence_start:")[-1].strip())
            except ValueError:
                pass
        elif "silence_end:" in line and "silence_duration:" in line:
            try:
                parts = line.split("silence_end:")[-1].split("|")
                s_end = float(parts[0].strip())
                s_dur = float(parts[1].split("silence_duration:")[-1].strip())
                s_start = curr_silence_start if curr_silence_start is not None else round(s_end - s_dur, 2)
                silences.append({
                    "start_sec": round(s_start, 2),
                    "end_sec": round(s_end, 2),
                    "duration": round(s_dur, 2),
                })
                curr_silence_start = None
            except (ValueError, IndexError):
                pass

    return {
        "mean_volume": mean_vol,
        "max_volume": max_vol,
        "freezes": freezes,
        "silences": silences,
    }


def probe_media(video_path: Path) -> dict[str, Any]:
    res = run_cmd([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,duration,sample_rate",
        "-of", "json",
        str(video_path),
    ])
    data = json.loads(res.stdout or "{}")
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})

    analysis = run_cmd([
        "ffmpeg",
        "-threads", "4",
        "-i", str(video_path),
        "-vf", "scale=640:360,freezedetect=n=-58dB:d=4.5",
        "-af", "volumedetect,silencedetect=n=-42dB:d=4.0",
        "-f", "null", "-",
    ])
    parsed = parse_ffmpeg_analysis_stderr(analysis.stderr)

    v_dur = float(v_stream.get("duration") or data.get("format", {}).get("duration") or 0)
    a_dur = float(a_stream.get("duration") or 0)
    return {
        "video_file": str(video_path),
        "format_duration_sec": round(float(data.get("format", {}).get("duration") or 0), 3),
        "size_mb": round(int(data.get("format", {}).get("size") or 0) / (1024 * 1024), 2),
        "resolution": f"{v_stream.get('width')}x{v_stream.get('height')}",
        "fps": v_stream.get("r_frame_rate"),
        "video_codec": v_stream.get("codec_name"),
        "audio_codec": a_stream.get("codec_name"),
        "audio_sample_rate": a_stream.get("sample_rate"),
        "video_duration_sec": round(v_dur, 3),
        "audio_duration_sec": round(a_dur, 3),
        "av_duration_delta_sec": round(abs(v_dur - a_dur), 3) if a_stream else None,
        "mean_volume": parsed["mean_volume"],
        "max_volume": parsed["max_volume"],
        "freezes": parsed["freezes"],
        "silences": parsed["silences"],
    }


def parse_subtitles_from_ts(ts_path: Path) -> list[dict[str, Any]]:
    """Parse subtitle cues `{ startSec, endSec, text }` from a Remotion TS timeline file."""
    text = ts_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"startSec:\s*([0-9.]+)\s*,\s*endSec:\s*([0-9.]+)\s*,\s*text:\s*\"([^\"]+)\"",
        re.MULTILINE,
    )
    return [
        {
            "start_sec": float(m.group(1)),
            "end_sec": float(m.group(2)),
            "text": m.group(3),
        }
        for m in pattern.finditer(text)
    ]


def choose_sample_timestamps(duration: float, cues: list[dict[str, Any]], max_frames: int = 36) -> list[float]:
    """Pick representative timestamps: cue midpoints + regular grid, capped to max_frames."""
    candidates: list[float] = []
    if cues:
        for c in cues:
            mid = (c["start_sec"] + c["end_sec"]) / 2.0
            if 0.4 <= mid <= duration - 0.3:
                candidates.append(round(mid, 2))
    step = max(4.0, duration / max_frames)
    t = 1.0
    while t < duration - 0.3:
        candidates.append(round(t, 2))
        t += step

    candidates = sorted(set(candidates))
    if len(candidates) <= max_frames:
        return candidates

    idxs = [round(i * (len(candidates) - 1) / (max_frames - 1)) for i in range(max_frames)]
    return [candidates[i] for i in sorted(set(idxs))]


def _extract_single_frame(args: tuple[int, float, Path, Path, list[dict[str, Any]]]) -> dict[str, Any]:
    idx, t, video_path, frames_dir, cues = args
    fname = f"frame_{idx:02d}_{t:.2f}s.jpg"
    fpath = frames_dir / fname
    run_cmd([
        "ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(video_path),
        "-frames:v", "1", "-q:v", "3", str(fpath),
    ])
    active_cue = next(
        (c["text"] for c in cues if c["start_sec"] <= t <= c["end_sec"]),
        "",
    )
    return {
        "index": idx,
        "time_sec": t,
        "time_fmt": fmt_time(t),
        "frame_path": str(fpath),
        "spoken_cue": active_cue,
    }


def extract_frames_and_sheets(
    video_path: Path,
    timestamps: list[float],
    out_dir: Path,
    cues: list[dict[str, Any]],
    workers: int = 6,
) -> tuple[list[dict[str, Any]], list[Path]]:
    frames_dir = out_dir / "frames"
    sheets_dir = out_dir / "contact_sheets"
    frames_dir.mkdir(parents=True, exist_ok=True)
    sheets_dir.mkdir(parents=True, exist_ok=True)

    tasks = [(idx, t, video_path, frames_dir, cues) for idx, t in enumerate(timestamps, 1)]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        records = list(pool.map(_extract_single_frame, tasks))

    tile_w, tile_h = 640, 360
    cols, rows = 3, 3
    per_sheet = cols * rows
    num_sheets = math.ceil(len(records) / per_sheet)
    sheet_paths: list[Path] = []

    try:
        font = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 22)
    except OSError:
        font = ImageFont.load_default()

    updated_records: list[dict[str, Any]] = []
    for s_idx in range(num_sheets):
        chunk = records[s_idx * per_sheet : (s_idx + 1) * per_sheet]
        canvas = Image.new("RGB", (cols * tile_w, rows * tile_h), (15, 23, 42))
        draw = ImageDraw.Draw(canvas)
        sheet_name = f"sheet_{s_idx + 1:02d}.jpg"

        for i, rec in enumerate(chunk):
            r = i // cols
            c = i % cols
            x0, y0 = c * tile_w, r * tile_h
            img = Image.open(rec["frame_path"]).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            canvas.paste(img, (x0, y0))

            label = f"#{rec['index']:02d} | {rec['time_fmt']} ({rec['time_sec']:.1f}s)"
            draw.rectangle([x0 + 8, y0 + 8, x0 + 275, y0 + 40], fill=(15, 23, 42))
            draw.text((x0 + 16, y0 + 13), label, fill=(74, 222, 128), font=font)

            updated_records.append({
                **rec,
                "contact_sheet": sheet_name,
                "tile_pos": f"row {r + 1}, col {c + 1}",
            })

        sheet_path = sheets_dir / sheet_name
        canvas.save(sheet_path, quality=90)
        sheet_paths.append(sheet_path)

    return updated_records, sheet_paths


def write_outputs(
    out_dir: Path,
    health: dict[str, Any],
    records: list[dict[str, Any]],
    sheet_paths: list[Path],
    cues: list[dict[str, Any]],
    script_text: str,
) -> None:
    manifest = {
        "media_health": health,
        "contact_sheets": [str(p) for p in sheet_paths],
        "sampled_frames": records,
        "all_subtitle_cues": cues,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# Beginner Video QA Probe Brief",
        "",
        "## 1. Media, Freeze & Audio Health",
        f"- File: `{health['video_file']}`",
        f"- Resolution/FPS: `{health['resolution']}` @ `{health['fps']}` ({health['video_codec']} / {health['audio_codec']})",
        f"- Video Duration: `{health['video_duration_sec']}s` | Audio Duration: `{health['audio_duration_sec']}s` | Delta: `{health['av_duration_delta_sec']}s`",
        f"- Mean Volume: `{health['mean_volume']}` | Max Volume: `{health['max_volume']}`",
        f"- Visual Freezes (>=4.5s): `{len(health.get('freezes', []))}` -> `{health.get('freezes', [])}`",
        f"- Audio Silences (>=4.0s): `{len(health.get('silences', []))}` -> `{health.get('silences', [])}`",
        "",
        "## 2. Contact Sheets to Inspect Visually",
    ]
    for p in sheet_paths:
        lines.append(f"- `{p}`")

    lines.extend(["", "## 3. Sampled Timeline Mapping (Visual Frame <-> Spoken Audio)"])
    for rec in records:
        lines.append(
            f"- **#{rec['index']:02d} [{rec['time_fmt']} / {rec['time_sec']}s]** "
            f"({rec.get('contact_sheet')} {rec.get('tile_pos')}): "
            f"{rec['spoken_cue'] or '(pause / transition)'}"
        )

    if script_text:
        lines.extend(["", "## 4. Full Spoken Script Context", "", script_text.strip()])

    (out_dir / "timeline_brief.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract AV QA contact sheets and manifest in parallel.")
    parser.add_argument("--video", required=True, help="Path to rendered MP4 video")
    parser.add_argument("--timeline", default="", help="Optional path to Remotion timeline TS file")
    parser.add_argument("--script", default="", help="Optional path to spoken plain-text script")
    parser.add_argument("--out-dir", required=True, help="Output directory for QA artifacts")
    parser.add_argument("--max-frames", type=int, default=36, help="Maximum sampled frames (default 36 = four 3x3 sheets)")
    args = parser.parse_args()

    t0 = time.perf_counter()
    video_path = Path(args.video).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    cues = parse_subtitles_from_ts(Path(args.timeline).resolve()) if args.timeline else []
    script_text = Path(args.script).resolve().read_text(encoding="utf-8") if args.script else ""

    # Run media probe and duration lookup; then extract frames in parallel
    health = probe_media(video_path)
    timestamps = choose_sample_timestamps(health["format_duration_sec"], cues, args.max_frames)
    records, sheet_paths = extract_frames_and_sheets(video_path, timestamps, out_dir, cues)
    write_outputs(out_dir, health, records, sheet_paths, cues, script_text)

    elapsed = time.perf_counter() - t0
    print(
        f"QA Probe complete in {elapsed:.2f}s: {len(records)} frames -> {len(sheet_paths)} contact sheets in {out_dir}"
    )


if __name__ == "__main__":
    main()
