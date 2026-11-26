# Nana + Karpathy Visual & Pedagogical Style Bible

Captured from `TechWorld with Nana` visual language and distilled across 15 production segments (`output/full_micrograd_course_bn.mp4`) and YouTube packaging. Follow these exact tokens and principles for every new video.

---

## 1. Color Palette (`NANA_COLORS` & `nana_theme.py`)

### Light Canvas (Remotion Slides, Code Views, Chapter Intros, Thumbnail)
- **Base Light Background (`NanaBackground`):** `#F5F7FA` subtle radial wash (`#EEF2FF` / `#ECFDF5` ambient glow) + crisp `48px` architectural grid (`rgba(15, 23, 42, 0.045)`).
- **Primary Dark Ink:** `#0F172A` / `#1E293B` (Slate-900 / Slate-800)
- **Muted Slate Ink:** `#475569` / `#64748B`
- **White Pill Header (`WhitePill`):** `#FFFFFF` fill, `1px solid #E2E8F0`, soft shadow, pill radius `999px`
- **Accent Blue:** `#1D4ED8` (Royal Blue) / `#2563EB`
- **Highlight Yellow Badge:** `#FEF08A` fill with `#CA8A04` border

### Dark Canvas (Floating `CodeCard`, `Manim` Math/Graph Canvas, Thumbnail Hero Box)
- **Deep Space Canvas (`BG_COLOR`):** `#0B1120`
- **Card / Panel Fill (`PANEL_BG`):** `#111A2E`
- **Sub-Card Fill (`SUB_BG`):** `#1E293B`
- **Code Editor BG (`NANA_COLORS.codeBg` / `DARK_CODE_BG`):** `#0F172A` or `#1E2028` with macOS window dots (`#FF5F56`, `#FFBD2E`, `#27C93F`)
- **Signature Neon Focus Green (`neonGreen`):** `#22C55E` border / `#4ADE80` bright value/grad text (`rgba(34, 197, 94, 0.14)` highlight fill)
- **Semantic Node & Stroke Accents:**
  - Cyan (`#22D3EE`): inputs, forward pass arrows, frame borders
  - Purple (`#A78BFA`): weights, optimizer steps, backward flow accents
  - Amber (`#FBBF24`): operations (`tanh`, `+`, `*`), Chain Rule callouts, highlight `Circumscribe`
  - Coral/Red (`#F87171`): bugs (`zero_grad()` trap), overfitting, warnings
  - Pink (`#F472B6`): comparison contrast / targets

---

## 2. Typography & Safe Rendering Rules

- **Bengali UI & Subtitles:** `Hind Siliguri` (`400, 500, 600, 700`) with fallback `"Nirmala UI", "Noto Sans Bengali", sans-serif`.
- **English UI / Headings:** `Inter` (`400, 600, 700, 800`).
- **Monospace Code:** `JetBrains Mono` (`400, 600, 700`) with `"Consolas", monospace`.
- **Manim Font Rule (CRITICAL):** ALWAYS call `safe_text()` from `nana_theme.py` (`pick_font()` switches to `Nirmala UI` whenever Unicode `\u0980–\u09FF` appears; sanitizes `✓`, `✗`, `→` in `Consolas`). NEVER pass raw Bengali strings to `Text(..., font="Consolas")`.
- **Bengali Conjunct Rule (CRITICAL):** Always write `র\u200d্যান্ডম` (with ZWJ `U+200D`), never `র্যান্ডম`.

---

## 3. Canvas Layout & Safe Zones (`1920x1080`, 30 FPS)

- **Top-Left `WhitePill` Zone:** Occupies roughly top `36px–110px`, left `44px–800px` (in Manim coords: `y > 2.65`, `x < -1.5`). Keep `SAFE_TOP_Y = 2.65` clear on full-screen Manim scenes! Never place floating gray sub-captions right underneath `WhitePill` above a tall `CodeCard`.
- **Bottom `SubtitleBar` Zone:** Occupies bottom ~`120px` center (in Manim coords: `y < -2.55`). Keep `SAFE_BOTTOM_Y = -2.55` strictly clear in all Manim scenes (`make_formula_banner` sits safely around `y = -2.0` to `-2.15`, above subtitles!).
- **Split-Screen Coding + Manim Recipe (Classic Nana/Micrograd Pattern):**
  - Left (`x: ~40..840`): `WhitePill` title at top-left, dark `CodeCard` (`width: 780–840`) cleanly centered vertically above `SubtitleBar`, optional `NanaMascot` (`scale ~0.68`) anchored cleanly without overlapping code lines or subtitles.
  - Right (`x: ~880..1880`): Scaled Manim dark visual card (`borderRadius: 20–24`, crisp border `#22D3EE` or `#1E293B`), showing real-time computational graph, bar chart, gradient curve, or architecture blocks!
- **Slide Component Library (`studio/src/components/`):**
  - `ChapterBadge` (`theme="light" | "dark"`): Centered 2–4s chapter opener with icon, Bengali title, chapter pill (`পর্ব XX`).
  - `ProblemGridSlide`: 2×2 / 3×2 summary cards (avoid unicode emojis in critical assets; use clean SVG badges when needed).
  - `SplitComparisonView` / `DiagonalSplitView`: Side-by-side "Old Way vs New Way" or "Micrograd vs PyTorch" contrast with `NanaMascot` (`coding` | `confused` | `thinking` | `thumbsup`).
  - `CodeCard`: Must pass `sceneStartSec={SCENE_START}`, omit `charCount` or use exact `matchText` for auto-measured neon green boxes, and keep `lineHeight >= 1.35 * fontSize` (safe helper handles `< 6` multipliers automatically).

---

## 4. Thumbnail Recipe (`1280x720`, `< 2 MB`)

- **Render via Remotion `<Still id="Thumbnail" />`**, NOT image diffusion models (preserves pixel-perfect Bengali conjuncts and code node labels).
- **3-Element Rule (Readable at mobile feed size):**
  1. **Left Headline Stack (`~58%` width):** Top dark pill (`"NO X! • বাংলা অ্যানিমেটেড কোর্স"`), large light-bg Bengali hook (`78–84px`), dark neon-green bordered centerpiece box (`64px`), blue/dark sub-headline (`54px`), and 2 bottom proof chips with **inline `<svg>` icons** (no broken OS emojis).
  2. **Top-Right Hero Visual (`~38%` width):** Slightly rotated (`-1.8deg`) dark code/graph card directly illustrating the flagship diagram from the course.
  3. **Bottom-Right `NanaMascot`:** Render with `staticPose` prop (`thumbsup` or `thinking`) and offset `right: ~130px` so YouTube's bottom-right timestamp badge never covers the mascot's face.

---

## 5. Bengali Beginner Pedagogy Style

1. **Hook with Confusion First:** Start every chapter with a relatable beginner question (`"কিন্তু এখানে একটা বিশাল ট্র্যাপ আছে..."`), NEVER dump formulas first.
2. **Code-First Intuition + Visual Mirror:** Show 2–5 lines of simple Python first (`a = Value(2.0)`), highlight the exact token spoken right now, and simultaneously animate the box/arrow on the right diagram.
3. **Strict No-Spoiler Timing:**
   - Do NOT show the fix/conclusion in the `WhitePill`, card title, output terminal, or banner until the exact tenth-of-a-second the narrator reveals it.
   - During `# ??? এখানে কী মিসিং?` beats, the header MUST stay curious (`"কোথায় ভুল হচ্ছে?"`), flipping to `"Common Bug: zero_grad()!"` at the reveal second.
4. **Clear Stale Highlights:** Whenever narration zooms out from a code line to a conceptual wrap-up banner, clear the green highlight (`endSec` stops cleanly) so viewers aren't distracted by an unrelated line.
5. **Micro-Pacing:** Aim for `2.0s–3.8s` per visual micro-beat and subtitle cue; never let a static frame sit unchanged for `>= 4.5s`.
