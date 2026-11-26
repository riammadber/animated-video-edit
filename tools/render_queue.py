"""Content-Hash-Cached Manim + Remotion Render Queue & Fast Probe Runner.

Features:
1. Content-hash caching (`work/manim_out/.scene_hashes.json`): skips re-rendering
   unchanged Manim scenes on delta v2 runs (saves 100% Manim time on TSX-only fixes).
2. Controlled concurrency (`--manim-workers 2` for 8-thread CPU) with `PYTHONPATH`
   configured so `from nana_theme import *` works out of the box.
3. Sequential Remotion composition render (`Concurrency=6`) + automatic `beginner_qa_probe.py`
   generation immediately after each segment completes.
4. Optional `--concat-master` lossless `ffmpeg -f concat -c copy` stitcher for `seg01..seg15`.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

SCENE_CLASS_RE = re.compile(r"^class\s+([A-Za-z0-9_]+)\s*\(\s*Scene\s*\)\s*:", re.MULTILINE)


def sha256_bytes(*blobs: bytes) -> str:
    h = hashlib.sha256()
    for b in blobs:
        h.update(b)
    return h.hexdigest()


def discover_manim_scenes(root: Path, segments: list[int]) -> list[tuple[int, Path, str]]:
    manim_dir = root / "work" / "manim_scenes"
    jobs: list[tuple[int, Path, str]] = []
    for seg in segments:
        for py_file in sorted(manim_dir.glob(f"seg{seg:02d}*.py")):
            src = py_file.read_text(encoding="utf-8")
            for m in SCENE_CLASS_RE.finditer(src):
                jobs.append((seg, py_file, m.group(1)))
    return jobs


def render_single_manim_scene(
    root: Path,
    py_file: Path,
    scene_class: str,
    theme_bytes: bytes,
    cache: dict[str, str],
    force: bool = False,
    preview: bool = False,
) -> tuple[str, float, bool]:
    """Returns `(scene_class, elapsed_sec, was_cached)`."""
    t0 = time.perf_counter()
    public_out = root / "studio" / "public" / "manim" / f"{scene_class}.mp4"
    public_out.parent.mkdir(parents=True, exist_ok=True)

    quality_tag = "preview-ql" if preview else "prod-qh"
    cache_key = f"{scene_class}:{quality_tag}" if preview else scene_class
    digest = sha256_bytes(py_file.read_bytes(), theme_bytes, scene_class.encode("utf-8"), quality_tag.encode("utf-8"))
    if not force and public_out.exists() and cache.get(cache_key) == digest:
        return scene_class, 0.0, True

    env = os.environ.copy()
    manim_dir = str(root / "work" / "manim_scenes")
    env["PYTHONPATH"] = manim_dir + os.pathsep + env.get("PYTHONPATH", "")

    media_dir = root / "work" / ("manim_preview" if preview else "manim_out") / scene_class
    manim_flags = ["-ql", "-r", "854,480", "--fps", "15"] if preview else ["-qh", "-r", "1920,1080", "--fps", "30"]
    cmd = [
        str(root / ".venv" / "Scripts" / "python.exe"),
        "-m",
        "manim",
        *manim_flags,
        "--media_dir",
        str(media_dir),
        str(py_file),
        scene_class,
    ]
    res = subprocess.run(cmd, cwd=str(root), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Manim failed for {scene_class} ({py_file.name}):\n{res.stdout}\n{res.stderr}")

    rendered_candidates = list((media_dir / "videos" / py_file.stem).rglob(f"{scene_class}.mp4"))
    rendered_candidates = [p for p in rendered_candidates if "partial_movie_files" not in p.parts]
    if not rendered_candidates:
        raise FileNotFoundError(f"Could not locate rendered MP4 for {scene_class} under {media_dir}")

    newest = max(rendered_candidates, key=lambda p: p.stat().st_mtime)
    shutil.copy2(newest, public_out)
    cache[cache_key] = digest
    return scene_class, time.perf_counter() - t0, False


def render_remotion_segment(root: Path, seg: int, qa_suffix: str = "", preview: bool = False) -> float:
    t0 = time.perf_counter()
    comp_id = f"Seg{seg:02d}"
    out_mp4 = (
        root / "output" / "previews" / f"seg{seg:02d}_preview.mp4"
        if preview
        else root / "output" / f"seg{seg:02d}.mp4"
    )
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    npx_bin = "npx.cmd" if sys.platform == "win32" else "npx"
    cmd = [
        npx_bin,
        "remotion",
        "render",
        "src/index.ts",
        comp_id,
        str(out_mp4),
    ]
    if preview:
        cmd.extend(["--scale", "0.5"])
    res = subprocess.run(
        cmd,
        cwd=str(root / "studio"),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(f"Remotion render failed for {comp_id}:\n{res.stdout}\n{res.stderr}")

    effective_suffix = qa_suffix or ("_preview" if preview else "")
    qa_dir_name = f"seg{seg:02d}{effective_suffix}"
    qa_out = root / "work" / "qa" / qa_dir_name
    probe_cmd = [
        str(root / ".venv" / "Scripts" / "python.exe"),
        str(root / "tools" / "beginner_qa_probe.py"),
        "--video",
        str(out_mp4),
        "--timeline",
        str(root / "studio" / "src" / "data" / f"seg{seg:02d}Timeline.ts"),
        "--script",
        str(root / "script" / "tts_plain_15" / f"seg{seg:02d}.txt"),
        "--out-dir",
        str(qa_out),
    ]
    p_res = subprocess.run(probe_cmd, cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p_res.returncode != 0:
        raise RuntimeError(f"QA probe failed for {comp_id}:\n{p_res.stdout}\n{p_res.stderr}")

    return time.perf_counter() - t0


def concat_master_course(root: Path, out_name: str = "full_micrograd_course_bn.mp4") -> Path:
    out_dir = root / "output"
    pilot = out_dir / "pilot_seg01.mp4"
    numbered = sorted(
        out_dir.glob("seg[0-9][0-9].mp4"),
        key=lambda p: int(p.stem[3:]),
    )
    if pilot.exists():
        ordered = [pilot] + [p for p in numbered if p.name != "seg01.mp4"]
    else:
        ordered = numbered
    if not ordered:
        raise FileNotFoundError(f"Cannot stitch master video; no segment MP4s found in {out_dir}")

    concat_txt = root / "work" / "concat_segments.txt"
    lines = [f"file '{p.resolve().as_posix()}'" for p in ordered]
    concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    master_out = out_dir / out_name
    res = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-c",
            "copy",
            str(master_out),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise RuntimeError(f"Master concat failed:\n{res.stderr}")
    return master_out


def main() -> None:
    parser = argparse.ArgumentParser(description="CPU-aware Manim + Remotion pipelined render queue.")
    parser.add_argument("--segments", nargs="*", type=int, default=[], help="Segments to render e.g. 12 13 14 15")
    parser.add_argument("--manim-only", action="store_true", help="Render only Manim scenes")
    parser.add_argument("--remotion-only", action="store_true", help="Render only Remotion + QA probe")
    parser.add_argument("--manim-workers", type=int, default=2, help="Parallel Manim processes (default 2 for 8-thread CPU)")
    parser.add_argument("--qa-suffix", default="", help="Optional suffix like _v2 for work/qa/<seg><suffix>")
    parser.add_argument("--force-manim", action="store_true", help="Ignore Manim content hash cache")
    parser.add_argument("--preview", action="store_true", help="Fast low-res scrub preview (-ql Manim + 0.5x Remotion + probe)")
    parser.add_argument("--concat-master", action="store_true", help="Concatenate rendered segments into master MP4")
    parser.add_argument("--master-name", default="full_micrograd_course_bn.mp4", help="Output filename for --concat-master")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    cache_path = root / "work" / "manim_out" / ".scene_hashes.json"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache: dict[str, str] = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    theme_file = root / "work" / "manim_scenes" / "nana_theme.py"
    theme_bytes = theme_file.read_bytes() if theme_file.exists() else b""

    if args.segments and not args.remotion_only:
        scenes = discover_manim_scenes(root, args.segments)
        mode_lbl = "PREVIEW -ql" if args.preview else "PROD -qh"
        print(f"[Manim Queue {mode_lbl}] Found {len(scenes)} scene(s) across segments {args.segments} (workers={args.manim_workers})", flush=True)
        with ThreadPoolExecutor(max_workers=args.manim_workers) as pool:
            futs = {
                pool.submit(
                    render_single_manim_scene,
                    root,
                    py_f,
                    cls_name,
                    theme_bytes,
                    cache,
                    args.force_manim,
                    args.preview,
                ): (seg, cls_name)
                for seg, py_f, cls_name in scenes
            }
            for fut in as_completed(futs):
                seg, cls_name = futs[fut]
                sc, dur, was_cached = fut.result()
                cache_path.write_text(json.dumps(cache, indent=2), encoding="utf-8")
                status = "CACHED (0.0s)" if was_cached else f"RENDERED in {dur:.1f}s"
                print(f"  [Seg{seg:02d}] {sc}: {status}", flush=True)

    if args.segments and not args.manim_only:
        for seg in args.segments:
            print(f"[Remotion + Probe{' PREVIEW' if args.preview else ''}] Rendering Seg{seg:02d}...", flush=True)
            dur = render_remotion_segment(root, seg, qa_suffix=args.qa_suffix, preview=args.preview)
            print(f"  [Seg{seg:02d}] Remotion + QA Probe complete in {dur:.1f}s", flush=True)

    if args.concat_master:
        master = concat_master_course(root, out_name=args.master_name)
        size_mb = master.stat().st_size / (1024 * 1024)
        print(f"[Master Video] Stitched {master} ({size_mb:.1f} MB)!", flush=True)


if __name__ == "__main__":
    main()
