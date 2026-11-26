export interface HighlightSpanInput {
  lineIndex: number;
  startSec: number;
  endSec: number;
  leftPercent?: number;
  widthPercent?: number;
  startChar?: number;
  charCount?: number;
  matchText?: string;
}

export interface ResolvedSpan {
  startChar: number;
  charCount: number;
}

/**
 * Prevents the seg09 `lineHeight={1.45}` -> `1.45px` squished-code bug.
 * Values < 6 are treated as unitless multipliers of `fontSize`.
 */
export function resolveLineHeightPx(fontSize: number, lineHeight?: number): number {
  if (lineHeight === undefined || lineHeight <= 0) {
    return 38;
  }
  if (lineHeight < 6) {
    return Math.round(fontSize * lineHeight);
  }
  return lineHeight;
}

/**
 * Resolves exact character start & width without manual character counting:
 * 1. Percentage highlights return null so caller uses percent mode.
 * 2. `matchText` finds the exact substring inside `lineText`.
 * 3. Explicit `startChar` + `charCount` are preserved for backward compatibility.
 * 4. Otherwise, auto-fits the trimmed non-whitespace span of `lineText`.
 */
export function resolveHighlightSpan(
  lineText: string,
  highlight: HighlightSpanInput
): ResolvedSpan | null {
  if (highlight.leftPercent !== undefined || highlight.widthPercent !== undefined) {
    return null;
  }

  if (highlight.matchText !== undefined && highlight.matchText.length > 0) {
    const idx = lineText.indexOf(highlight.matchText);
    if (idx >= 0) {
      return { startChar: idx, charCount: highlight.matchText.length };
    }
  }

  if (highlight.startChar !== undefined && highlight.charCount !== undefined) {
    return {
      startChar: highlight.startChar,
      charCount: highlight.charCount,
    };
  }

  const trimmedStart = lineText.trimStart();
  if (trimmedStart.length === 0) {
    return null;
  }

  const startChar = lineText.length - trimmedStart.length;
  const charCount = trimmedStart.trimEnd().length;
  return { startChar, charCount };
}

/**
 * Evaluates cue activity using unified global timestamps when `sceneStartSec` is set.
 */
export function isCueActive(
  localSec: number,
  startSec: number,
  endSec: number,
  sceneStartSec = 0
): boolean {
  const effectiveSec = localSec + sceneStartSec;
  return effectiveSec >= startSec && effectiveSec <= endSec;
}

export function resolveChapterBadgeColors(theme: "light" | "dark" = "light"): {
  counterColor: string;
  subtitleColor: string;
} {
  if (theme === "dark") {
    return {
      counterColor: "#F8FAFC",
      subtitleColor: "#CBD5E1",
    };
  }
  return {
    counterColor: "#0F172A",
    subtitleColor: "#334155",
  };
}
