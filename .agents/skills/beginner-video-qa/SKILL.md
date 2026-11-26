---
name: beginner-video-qa
description: Audit rendered tutorial MP4 videos (and 1280x720 thumbnails) as a true beginner student for Audio-Visual Sync, subtitle timing, visual clarity, and conceptual understandability. Supports parallel sheet fan-out and Delta-Only v2 re-audits.
---

# Beginner Video QA & AV-Sync Audit (v3 — Lesson-Hardened)

## Purpose
Act as a **first-time beginner student** watching a Bengali TechWorld-with-Nana-style tutorial. Verify:
1. Voiceover and on-screen visuals/code/animations/subtitles are tightly synchronized at every second.
2. Every concept, equation, and line of code is explained without premature spoilers or unintroduced jargon.
3. Zero visual freezes (`>= 4.5s`), dead-air silences (`>= 4.0s`), Tofu glyphs, clipped highlights, contrast washouts, or collisions exist.

## Workflow
1. **Run the fast parallel QA probe** (if `work/qa/<name>/timeline_brief.md` does not yet exist):
   ```powershell
   & ".\.venv\Scripts\python.exe" "tools\beginner_qa_probe.py" --video "output\<video>.mp4" --timeline "<timeline.ts>" --script "<script.txt>" --out-dir "work\qa\<name>"
   ```
2. **Inspect `work/qa/<name>/timeline_brief.md`** for `Visual Freezes`, `Audio Silences`, media duration match, and timestamped speech map.
3. **Parallel Contact Sheet Audit + Lead Pedagogy Pass**:
   - Fan out visual scanning across `work/qa/<name>/contact_sheets/sheet_01.jpg`, ... via `read_file`. Inspect full-res `frames/` tiles only when something looks tight, clipped, dim, or out of sync.
   - Run a **Lead Pedagogy & Continuity Pass** comparing script, `timeline.ts`, Manim `.py`, and cross-segment facts (`facts_ledger`).
   - **Delta-Only v2 Rule**: On `v2+` revisions, skip sheets that already scored `PASS (0 P0/P1)` in `v1` and were untouched by edits; re-audit ONLY modified sheets + boundary transitions + probe `Freezes=0, Silences=0`.
4. **Hardened Regression Checklist (Learned from `Seg01`–`Seg15` + Thumbnail):**
   - **No Premature Spoilers:** Did a `WhitePill`, banner, output terminal, or highlight reveal the answer/bug before the narrator asked or stated it?
   - **Zero Contrast Washout (`Indicate` Bug):** Is any pill/badge unreadable because background and text flashed to the same color (e.g., `Indicate(pill, color=PURPLE/GREEN)`)?
   - **Zero Transition Ghosting & Dim Reveals:** Do two headers/banners overlap during cross-fade, or is a new badge still faint (`opacity < 0.9`) when spoken?
   - **Bounds & Plot Clearances:** Does pulse scaling push text outside a container box, or does a pill overlap chart axes/bars or `SubtitleBar` (`y < -2.55`) or `WhitePill` (`y > 2.65`)?
   - **Stale Highlight Check:** Does a green `CodeCard` box linger on an unrelated line during a full-card summary beat?
   - **Continuity & Math Truth:** Do parameter counts, dimensions, variable names (`MLP(3, [4,4,1])`, `41 Params`), and printed values match prior segments?
   - **Thumbnails (`<Still>`):** Verify mascot visibility (`staticPose`), crisp SVG icons (no broken Chromium Unicode emojis), `< 2 MB` size, and bottom-right duration safe zone.
5. **Write structured review** to `qa_reports/<name>_review.md` with exact timestamps (`MM:SS / SS.ss`), `"কি বুঝি নাই"`, and `"কীভাবে Improve করবেন"`.

## Verdict Rule
- **`PASS`**: AV Sync >= 8.5/10, Beginner Clarity >= 8.5/10, Visual Polish >= 8.5/10, and **0 P0/P1 issues** (`Freezes = 0`, `Silences = 0`).
- **`NEEDS_IMPROVEMENT`**: Any P0/P1 issue or any score < 8.5/10. List exact file/timestamp fixes.
