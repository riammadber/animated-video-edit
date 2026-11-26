# Nana-Style Animated Technical Video Studio

A deterministic, multi-agent-ready **Remotion v4 + Manim + Faster-Whisper + Automated QA** production pipeline for creating **TechWorld-with-Nana-inspired animated coding & AI tutorial videos** (tested at full course scale on a 41m41s, 15-segment animated Bengali Deep Learning course).

---

## What This Project Does

Instead of manually keyframing hours of screen recordings, this studio turns any source video, lecture transcript, or codebase into synchronized, beginner-friendly animated explainers:

- **Clean Signature Aesthetic:** Light architectural canvas (`#F5F7FA`) paired with floating dark macOS code cards (`CodeCard`), neon-green animated highlights, crisp Bengali + English typography (`Hind Siliguri`, `Inter`, `JetBrains Mono`), vector mascot poses (`NanaMascot`), chapter intros (`ChapterBadge`), and dark **Manim** mathematical/graph animations (`nana_theme.py`).
- **Zero-Token Automation Harness (`tools/`):** Python CLI tools handle video ingest, `silencedetect` + `faster-whisper` audio alignment, pre-render static bug checks, CPU-aware rendering with content-hash caching, fast low-res scrub previews, and automated AV-sync QA sheets.
- **Built-in AI Agent Skills (`.agents/skills/`):** Includes step-by-step runbooks (`nana-style-bengali-video` & `beginner-video-qa`) with a complete style bible and real regression guardrails so an AI coding agent can turn a new source video into finished episodes cleanly.

---

## Production Pipeline Architecture

```mermaid
flowchart TD
    A["Source Video / Codebase"] --> B["1. source_ingest.py (Scene Frames + Whisper Transcript)"]
    B --> C["2. Script & facts_ledger.json (Lock Exact Math/Code)"]
    C --> D["3. Voiceover -> align_batch.py (Speech Islands + Timeline Brief)"]
    D --> E["4. Author Segments (Remotion TSX + Timeline TS + Manim PY)"]
    E --> F["5. preflight_gate.py --facts-ledger --typecheck (0-Token Lint)"]
    F -->|"PASS"| G["6. render_queue.py --preview (~45s Low-Res Scrub)"]
    F -->|"FAIL"| E
    G -->|"Freezes=0 & Layout Clean"| H["7. render_queue.py (1080p Manim Cache -> Remotion -> QA Probe)"]
    H --> I["8. beginner_qa_probe.py Contact Sheets + QA Verdict >= 8.5/10"]
    I --> J["9. render_queue.py --concat-master (Lossless ffmpeg Stitch)"]
```

---

## Repository Structure

```text
.
├── .agents/skills/
│   ├── nana-style-bengali-video/   # End-to-end production runbook, style bible & guardrail log
│   └── beginner-video-qa/          # Beginner-persona AV sync & clarity QA protocol
├── docs/
│   └── beginner_qa_agent_plan.md   # QA observation harness specification
├── studio/                         # Remotion v4 + React 19 video studio
│   ├── package.json
│   ├── remotion.config.ts
│   ├── src/
│   │   ├── Root.tsx                # Starter Remotion entry (add Seg01..SegNN & Thumbnail here)
│   │   ├── components/             # Reusable Nana-style React UI kit
│   │   │   ├── ChapterBadge.tsx
│   │   │   ├── CodeCard.tsx        # Auto-measured green highlight boxes + sceneStartSec clock
│   │   │   ├── codeCardHelpers.ts
│   │   │   ├── DiagonalSplitView.tsx
│   │   │   ├── FloatingWidgets.tsx # WhitePill, InfoCard
│   │   │   ├── NanaBackground.tsx
│   │   │   ├── NanaMascot.tsx      # 4 poses + staticPose prop for thumbnails
│   │   │   ├── ProblemGridSlide.tsx
│   │   │   ├── SplitComparisonView.tsx
│   │   │   └── SubtitleBar.tsx
│   │   ├── compositions/           # Place your Seg01.tsx, Seg02.tsx, Thumbnail.tsx here
│   │   └── data/                   # Place seg01Timeline.ts, seg02Timeline.ts here
│   └── tests/
│       └── codeCardHelpers.test.mts
├── tests/                          # Python unit tests for Manim theme & pipeline tools
│   ├── test_nana_theme.py
│   └── test_pipeline_tools.py
├── tools/                          # Deterministic CLI pipeline scripts
│   ├── source_ingest.py            # Extract audio, scene keyframes & Whisper transcript
│   ├── align_batch.py              # Single-load Whisper + ffmpeg silencedetect packet builder
│   ├── preflight_gate.py           # Pre-render TS, gap, Tofu font, freeze-hold & ledger gate
│   ├── render_queue.py             # Cached Manim (-ql/-qh) + Remotion + QA Probe + concat
│   └── beginner_qa_probe.py        # Fast ThreadPool contact sheets + freezedetect + silencedetect
├── work/
│   └── manim_scenes/
│       └── nana_theme.py           # Safe fonts (Nirmala UI guard), TimelineClock & BeatSequencer
├── output/                         # Rendered segment MP4s, previews & thumbnails (gitignored)
└── requirements.txt
```

---

## Prerequisites

- **Node.js** `>= 20` and `npm`
- **Python** `>= 3.11`
- **FFmpeg & FFprobe** installed and available on `PATH`
- **Manim Community** system dependencies (Cairo / Pango / `Nirmala UI` or Noto Bengali fonts if rendering Bengali text in Manim scenes)

---

## Quick Setup

### 1. Clone and install Python environment
```bash
git clone https://github.com/riammadber/animated-video-edit.git
cd animated-video-edit

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Install Remotion studio dependencies
```bash
cd studio
npm install
cd ..
```

### 3. Verify everything works
```bash
# Python harness & Manim theme tests (14 unit tests)
python -m unittest discover -s tests -v

# Studio TypeScript + helper unit tests (6 unit tests)
cd studio
npm run typecheck
npm test
cd ..
```

---

## How to Produce a Video (Step-by-Step)

### Option A: Using an AI Coding Agent (Recommended)
Open this repo in your AI coding workspace and provide a source video or topic:
> *"Turn `my_tutorial.mp4` into an animated Bengali tutorial in Nana style."*

The agent automatically reads [.agents/skills/nana-style-bengali-video/SKILL.md](./.agents/skills/nana-style-bengali-video/SKILL.md) and executes all stages, using [.agents/skills/beginner-video-qa/SKILL.md](./.agents/skills/beginner-video-qa/SKILL.md) to verify zero visual freezes, zero spoilers, and crisp typography.

### Option B: Manual CLI Pipeline

1. **Ingest a source video** (extracts metadata, scene frames, timestamped Whisper transcript, and starter `work/specs/facts_ledger.json`):
   ```bash
   python tools/source_ingest.py --video path/to/source.mp4 --model base
   ```
2. **Prepare segmented scripts & voiceovers** in `studio/public/audio/voice_01.mp3`, `voice_02.mp3`, ... then align acoustic timestamps:
   ```bash
   python tools/align_batch.py --segments 1 2 3
   ```
3. **Author your scenes** using reusable components from `studio/src/components/` and `TimelineClock` / `BeatSequencer` from `work/manim_scenes/nana_theme.py`, and register `Seg01`, `Seg02`, ... in `studio/src/Root.tsx`.
4. **Run the 5-second deterministic preflight gate BEFORE rendering:**
   ```bash
   python tools/preflight_gate.py --segments 1 2 3 --max-gap 3.5 --typecheck
   ```
5. **Run a fast low-res scrub preview** (`480p` Manim + `0.5x` Remotion + freeze/silence probe):
   ```bash
   python tools/render_queue.py --segments 1 --preview
   ```
   Inspect `work/qa/seg01_preview/timeline_brief.md` and contact sheets in `work/qa/seg01_preview/contact_sheets/`.
6. **Render production `1080p` (`30fps`) segments:**
   ```bash
   python tools/render_queue.py --segments 1 2 3 --manim-workers 2
   ```
   (Unchanged Manim scenes are automatically skipped via `work/manim_out/.scene_hashes.json`.)
7. **Concatenate all approved segments losslessly into one master MP4:**
   ```bash
   python tools/render_queue.py --concat-master --master-name full_course.mp4
   ```

---

## Built-in Quality Guardrails

- **No Bengali Tofu (`[09A7]`):** `safe_text()` in `nana_theme.py` auto-switches from monospace to `Nirmala UI` whenever Unicode `\u0980–\u09FF` appears, and `preflight_gate.py` blocks raw `Consolas` Bengali calls.
- **Auto-Measured Code Highlights:** `CodeCard` supports `matchText` and `sceneStartSec` so green highlight boxes never clip brackets or drift inside Remotion `<Sequence>` blocks.
- **Ghost-Free Transitions & Contrast Safety:** `BeatSequencer.swap()` finishes `FadeOut` before `FadeIn`, `BeatSequencer.highlight_pill()` uses `Circumscribe` instead of contrast-washing `Indicate()`, and `preflight_gate.py` flags static `wait_until` holds longer than `4.4s`.
- **Automated Freeze & Silence Detection:** `beginner_qa_probe.py` uses `ThreadPoolExecutor` + `ffmpeg freezedetect` + `silencedetect` and packs `3x3` timestamped contact sheets for fast visual auditing.
