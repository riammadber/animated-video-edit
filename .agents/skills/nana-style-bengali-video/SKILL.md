---
name: nana-style-bengali-video
description: End-to-end blueprint to recreate or produce TechWorld-with-Nana + Karpathy style Bengali animated technical tutorial videos (Remotion + Manim + Python pipeline + YouTube packaging) from any source video, code walkthrough, or topic—without ever needing the original Nana reference video again.
---

# Nana-Style Bengali Animated Tutorial Production

Use this skill whenever the user gives you a source tutorial video, lecture, script, codebase, or topic and asks to recreate/produce it in the **"Nana style"** (clean light architectural canvas paired with dark floating macOS code cards, neon-green highlights, dark Manim math/graph animations, flat vector developer mascot, conversational Bengali narration, and beginner-verified AV sync).

**Reference Files (Progressive Disclosure — read only when needed):**
- Full visual tokens, layout recipes, typography, and pedagogy spec: [style-bible.md](./references/style-bible.md)
- Real historical bugs (`Seg01`–`Seg15` & Thumbnail) and deterministic guardrails: [mistakes-and-guardrails.md](./references/mistakes-and-guardrails.md)
- Starter React/Remotion & Manim components: `./templates/`
- Deterministic Python pipeline harness: `./scripts/`

---

## Architecture Overview (Speed + Zero Re-Render Philosophy)

> Separate **API/LLM parallelism** (parallel segment authoring & parallel contact-sheet QA) from **CPU-bound local rendering** (queued Manim & Remotion processes) and **0-token Python guardrails** (`align_batch.py`, `preflight_gate.py`, `render_queue.py`, `beginner_qa_probe.py`).

```text
Source Video / Codebase
   │
   ▼  [Stage 1: 0-Token Ingest & Facts Lock]
source_ingest.py (frames + Whisper) -> facts_ledger.json + Bengali Segmented Scripts
   │
   ▼  [Stage 2: Voiceover + Batch Acoustic Align (0-Token)]
voice_01..NN.mp3 -> align_batch.py -> work/specs/segXX_packet.json
   │
   ▼  [Stage 3: Scaffold (new repo only)]
Copy ./templates/* -> studio/src/components/ & work/manim_scenes/nana_theme.py (w/ BeatSequencer)
Copy ./scripts/*   -> tools/ (source_ingest, align_batch, preflight_gate, render_queue, beginner_qa_probe)
   │
   ▼  [Stage 4: Parallel Wave Authoring]
Wave of 3-4 segments in parallel: SegXX.tsx + segXXTimeline.ts + segXX_scenes.py
   │
   ▼  [Stage 5: 5-Second Deterministic Gate]
preflight_gate.py --facts-ledger --typecheck + unittest + npm test (Fix ALL errors BEFORE rendering!)
   │
   ▼  [Stage 6: Low-Res Scrub -> Full Render Queue -> Hybrid QA]
render_queue.py --preview (~45s scrub -> Freezes=0?) -> render_queue.py (1080p) -> beginner-video-qa (Delta v2)
   │
   ▼  [Stage 7: Master Assembly & YouTube Pack]
ffmpeg -c copy master MP4 + Remotion <Still id="Thumbnail"> (1280x720 <2MB) + YT Titles
```

---

## Step-by-Step Workflow

### Stage 1: Ingest Source Video & Lock Ground-Truth Math/Code
1. **Transcribe & Extract Scenes (`tools/source_ingest.py`):**
   - Run `python tools\source_ingest.py --video "<source.mp4>"` to automatically extract metadata, `16kHz` audio, scene-change slides into `work/ingest/frames/`, a timestamped Whisper transcript (`work/ingest/transcript.md` + `.json`), and a starter `work/specs/facts_ledger.json`.
   - Split the full lesson into logical **1.5–3.5 minute segments** (`seg01`..`segNN`), each with one clear pedagogical arc.
2. **Verify Exact Output (`work/specs/facts_ledger.json`):**
   - Before writing any animation or script, execute all code examples cleanly in Python/target runtime and lock exact numerical outputs, dimensions, parameter counts, `shared_constants`, and `forbidden_substrings` in `work/specs/facts_ledger.json` (checked automatically by `preflight_gate.py`).
   - **Rule:** Never hallucinate intermediate values or change variable/architecture names across segments (e.g., `MLP(3, [4, 4, 1])` = `41 Params` everywhere).
3. **Write Conversational Bengali Scripts (`script/tts_plain_XX/`):**
   - Follow Nana + Karpathy flow: **Why / Beginner Question → Intuitive Analogy / Mental Model → Visual Diagram → Line-by-Line Code → Concrete Calculation → Real-World Verification**.
   - Keep natural spoken Dhaka/standard Bengali; preserve technical identifiers in English (`Neural Network`, `Backpropagation`, `loss.backward()`, `PyTorch`).
   - Spell out punctuation/numbers for natural TTS pacing, avoid robotic literal translation, and check every Bengali conjunct (use `র\u200d্যান্ডম`, never broken `র্যান্ডম`).

### Stage 2: Voiceover & Batch Alignment (`tools/align_batch.py`)
1. Produce segmented clean audio (`studio/public/audio/voice_01.mp3` ... `voice_NN.mp3`).
2. Run `align_batch.py` (loads `WhisperModel('base', compute_type='int8', beam_size=1)` **once** + `ffmpeg silencedetect`) to produce:
   - Acoustic speech islands (exact start/end of every spoken phrase)
   - Draft subtitle cues (`<= 3.8s` per beat so screen motion never stagnates)
   - Compact spec packet `work/specs/segXX_packet.json` for authoring agents (saves ~60% input context tokens!).

### Stage 3: Workspace Scaffolding (If New Video Folder)
If starting in a fresh directory without an existing Remotion + Manim studio:
1. Initialize `studio/` (`Remotion v4`, `React 19`, `@remotion/google-fonts`, `TypeScript`) with `remotion.config.ts` (`Config.setConcurrency(4)` or `6` matching physical threads — DO NOT omit `"type": "module"` avoidance check if Remotion CJS requires it).
2. Copy all reusable starter components from `./templates/` into `studio/src/components/` and `work/manim_scenes/nana_theme.py`, and copy `./scripts/*.py` into `tools/`.
3. Verify shared baseline immediately: `npm run typecheck`, `npm test`, and `python -m unittest discover -s tests`.

### Stage 4: Parallel Wave Authoring (`Seg01`–`SegNN`)
1. Pre-register all compositions in `studio/src/Root.tsx` BEFORE launching wave subagents so parallel agents never touch `Root.tsx` or collide on files.
2. Each segment subagent strictly owns ONLY its 3 files:
   - `studio/src/data/segXXTimeline.ts` (audio duration, scene start/end, tight `<= 3.8s` subtitle cues, code lines, exact `matchText` green highlight intervals, spoken reveals)
   - `work/manim_scenes/segXX_scenes.py` (importing `nana_theme.py`, using `TimelineClock`, `safe_text`, `SAFE_TOP_Y = 2.65`, `SAFE_BOTTOM_Y = -2.55`)
   - `studio/src/compositions/SegXX.tsx` (orchestrating Remotion scenes, `CodeCard` with `sceneStartSec`, `ChapterBadge`, `WhitePill`, `NanaMascot`, `SubtitleBar`)
3. **Mandatory Timing & Visual Rules (Never Violate):**
   - **Zero Spoilers:** Never display the answer, bug fix (`zero_grad()`), or final summary badge in a `WhitePill`, `CodeCard` header, or `Manim` banner before the narrator speaks that reveal!
   - **No Visual Freeze > 3.8s:** Every `SubtitleCue` or `TimelineClock.wait_until` span > 3.8s MUST have an active visual beat (highlight shift, `Circumscribe`, arrow pulse, curve dot motion, or pill reveal).
   - **Sequential Transitions Only:** Finish `FadeOut(old_group, run_time=0.35)` BEFORE starting `FadeIn(new_group)` in the same UI slot (zero ghosting/overlap).
   - **Contrast & Bounds:** Never `Indicate(..., color=GREEN/PURPLE/BLUE)` on dark filled pills (use `Circumscribe(..., color=AMBER)` or target the inner text sub-mobject). Scale-pulse animations must stay inside container padding. Never place badges inside chart plot areas.

### Stage 5: Deterministic Preflight Gate (`0 Tokens, ~5 Seconds`)
Before ANY full MP4 render, run:
```powershell
python tools\preflight_gate.py --segments <list> --max-gap 3.5 --typecheck
```
Fix **100%** of `[FAIL]` issues (TypeScript errors, Bengali Tofu `Consolas`, `r\u200d্যান্ডম` conjunct, `SAFE_BOTTOM_Y` collision, unindexed pill `Indicate`, `> 4.4s` static `wait_until` hold, subtitle gap/overrun, scene continuity mismatch) BEFORE rendering!

### Stage 6: Low-Res Scrub Check -> CPU-Aware Render Queue & Hybrid Parallel QA
1. **Fast 45s Scrub Preview BEFORE Full `1080p`:**
   - Run `python tools\render_queue.py --segments <N> --preview` (`manim -ql` 480p15fps + Remotion `--scale 0.5` + `beginner_qa_probe.py`) and inspect `work/qa/seg<N>_preview/timeline_brief.md` + contact sheets to verify `Freezes=0`, zero contrast washouts, and zero ghosting BEFORE burning minutes on `1080p`.
2. **Full `1080p` Queued Render (Never flood CPU with parallel Chromium renders):**
   - Run `python tools\render_queue.py --segments <N> --manim-workers 2` (uses content-hash cache `work/manim_out/.scene_hashes.json` to skip unchanged Manim scenes on `v2` fixes).
3. **Run `beginner-video-qa` Skill:**
   - Tip: Keep `studio/public/` asset-scoped per course so Remotion doesn't redundantly copy hundreds of MB on every render.
   - Fan out 1 `flash` visual scanner per `sheet_0X.jpg` + 1 `Carbon High` Lead Pedagogy reviewer checking AV sync, code/math truth, and spoilers.
   - Require `>= 8.5/10` (aim `>= 9.0/10`) across AV Sync, Beginner Clarity, and Visual Polish with **0 P0/P1 issues**.
   - On revisions, apply **Delta-Only QA** (only modified sheets + boundary transitions + `freezedetect == 0`).

### Stage 7: Master Assembly & YouTube Packaging
1. **Lossless Master Stitch:** Concatenate approved `output/seg01.mp4`..`segNN.mp4` using `render_queue.py --concat-master` (`ffmpeg -f concat -c copy`), then verify with `ffprobe` (duration, `1920x1080`, `30fps`, `h264`, `aac 48000Hz`).
2. **YouTube Thumbnail (`1280x720`, `< 2 MB`):**
   - Build a `<Still id="Thumbnail" width={1280} height={720} />` in Remotion (NOT an AI diffusion generator that mangles Bengali text!).
   - Pass `staticPose` to `NanaMascot` (because frame `0` has `spring(frame=0) === 0`!), use **crisp inline `<svg>` icons** instead of OS emojis, shift the mascot slightly left of the bottom-right corner (`right: ~130`) so YouTube's duration badge won't cover it, and export both `youtube_thumbnail.png` and `youtube_thumbnail.jpg` (`quality=92`, verified `<= 2 MB`).
3. **YouTube Titles:** Provide Bengali-first, Banglish/curiosity-hook, and SEO-search title options matching the video's exact value proposition.
