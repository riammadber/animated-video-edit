"""0-Token Source Video Ingest & Scene/Transcript Digest Builder (`v3 Pipeline`).

Given any new source tutorial video (MP4/MKV/WEBM/MOV), this script prepares
everything a fresh chat needs in `work/ingest/` and `work/specs/facts_ledger.json`:
1. `ffprobe` media metadata (duration, resolution, fps)
2. Fast `16kHz mono WAV` audio extraction for Whisper
3. Scene-change keyframe extraction (`select='gt(scene,0.35)'`, capped cleanly)
4. Single-load `faster-whisper` (`int8`, `beam_size=1`) timestamped transcript
   (`work/ingest/transcript.json` + `work/ingest/transcript.md`)
5. Starter `work/specs/facts_ledger.json` skeleton (never overwrites existing ledger)
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any


def probe_video_metadata(video_path: Path) -> dict[str, Any]:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,width,height,r_frame_rate",
            "-of",
            "json",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {video_path}:\n{res.stderr}")
    data = json.loads(res.stdout or "{}")
    duration = round(float(data.get("format", {}).get("duration") or 0.0), 3)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    return {
        "path": str(video_path),
        "filename": video_path.name,
        "duration_sec": duration,
        "width": int(v_stream.get("width") or 0),
        "height": int(v_stream.get("height") or 0),
        "fps": v_stream.get("r_frame_rate") or "unknown",
    }


def extract_audio_wav(video_path: Path, wav_out: Path) -> None:
    wav_out.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(wav_out),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg WAV extraction failed:\n{res.stderr}")


def extract_key_frames(
    video_path: Path,
    frames_dir: Path,
    *,
    scene_threshold: float = 0.35,
    max_frames: int = 24,
) -> list[str]:
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old in frames_dir.glob("frame_*.jpg"):
        old.unlink()

    res = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-vf",
            f"select='gt(scene,{scene_threshold})',scale=960:-2",
            "-vsync",
            "vfr",
            "-frames:v",
            str(max_frames),
            str(frames_dir / "frame_%03d.jpg"),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg frame extraction failed:\n{res.stderr}")

    extracted = sorted(p.name for p in frames_dir.glob("frame_*.jpg"))
    if not extracted:
        # Fallback periodic sampling (~every 30s, capped at max_frames) for static talks
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(video_path),
                "-vf",
                "fps=1/30,scale=960:-2",
                "-frames:v",
                str(max_frames),
                str(frames_dir / "frame_%03d.jpg"),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        extracted = sorted(p.name for p in frames_dir.glob("frame_*.jpg"))
    return extracted


def transcribe_audio_whisper(
    wav_path: Path,
    *,
    model_size: str = "base",
    language: str | None = None,
) -> dict[str, Any]:
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    kwargs: dict[str, Any] = {"beam_size": 1, "vad_filter": True}
    if language:
        kwargs["language"] = language
    segs_iter, info = model.transcribe(str(wav_path), **kwargs)
    segments = [
        {
            "id": i + 1,
            "start": round(float(s.start), 2),
            "end": round(float(s.end), 2),
            "text": s.text.strip(),
        }
        for i, s in enumerate(segs_iter)
        if s.text.strip()
    ]
    return {
        "detected_language": getattr(info, "language", language or "unknown"),
        "language_probability": round(float(getattr(info, "language_probability", 0.0)), 3),
        "segment_count": len(segments),
        "segments": segments,
    }


def format_transcript_markdown(meta: dict[str, Any], transcript: dict[str, Any], frames: list[str]) -> str:
    lines = [
        f"# Source Ingest Digest: `{meta['filename']}`",
        "",
        f"- **Duration:** `{meta['duration_sec']:.2f}s` ({meta['width']}x{meta['height']} @ `{meta['fps']}`)",
        f"- **Detected Language:** `{transcript.get('detected_language', 'skipped')}`",
        f"- **Extracted Scene Frames:** `{len(frames)}` saved in `work/ingest/frames/`",
        "",
        "## Timestamped Transcript",
        "",
    ]
    for seg in transcript.get("segments", []):
        mm, ss = divmod(int(seg["start"]), 60)
        lines.append(f"- **[{mm:02d}:{ss:02d} / {seg['start']:.2f}s - {seg['end']:.2f}s]** {seg['text']}")
    return "\n".join(lines) + "\n"


def build_facts_ledger_skeleton(meta: dict[str, Any]) -> dict[str, Any]:
    return {
        "source_video": meta["filename"],
        "duration_sec": meta["duration_sec"],
        "shared_constants": {},
        "forbidden_substrings": [],
        "notes": "Lock exact parameter counts, architectures, and code outputs BEFORE segment authoring.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest a source video into work/ingest/ for Nana-style recreation.")
    parser.add_argument("--video", required=True, help="Path to source video (MP4/MKV/MOV)")
    parser.add_argument("--out-dir", default="work/ingest", help="Output directory (default: work/ingest)")
    parser.add_argument("--model", default="base", help="Whisper model size (default: base)")
    parser.add_argument("--language", default=None, help="Optional ISO language hint e.g. en, bn")
    parser.add_argument("--max-frames", type=int, default=24, help="Max scene frames to extract")
    parser.add_argument("--skip-transcribe", action="store_true", help="Skip Whisper transcription")
    args = parser.parse_args()

    video_path = Path(args.video).resolve()
    if not video_path.exists():
        raise FileNotFoundError(f"Source video not found: {video_path}")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = probe_video_metadata(video_path)
    wav_path = out_dir / "source_audio.wav"
    extract_audio_wav(video_path, wav_path)
    frames = extract_key_frames(video_path, out_dir / "frames", max_frames=args.max_frames)

    if args.skip_transcribe:
        transcript = {"detected_language": "skipped", "segment_count": 0, "segments": []}
    else:
        transcript = transcribe_audio_whisper(wav_path, model_size=args.model, language=args.language)

    (out_dir / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "transcript.json").write_text(json.dumps(transcript, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "transcript.md").write_text(format_transcript_markdown(meta, transcript, frames), encoding="utf-8")

    ledger_path = out_dir.parent / "specs" / "facts_ledger.json"
    if not ledger_path.exists():
        ledger_path.parent.mkdir(parents=True, exist_ok=True)
        ledger_path.write_text(json.dumps(build_facts_ledger_skeleton(meta), indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"[INGEST DONE] {meta['filename']} ({meta['duration_sec']:.1f}s) -> "
        f"{len(frames)} frames, {transcript['segment_count']} transcript chunks -> {out_dir}",
        flush=True,
    )


if __name__ == "__main__":
    main()
