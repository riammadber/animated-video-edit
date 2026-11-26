import assert from "node:assert/strict";
import test from "node:test";
import {
  isCueActive,
  resolveChapterBadgeColors,
  resolveHighlightSpan,
  resolveLineHeightPx,
} from "../src/components/codeCardHelpers.ts";

test("resolveLineHeightPx converts multiplier (<6) to pixels and preserves pixel values", () => {
  assert.equal(resolveLineHeightPx(23, undefined), 38);
  assert.equal(resolveLineHeightPx(18, 1.5), 27);
  assert.equal(resolveLineHeightPx(20, 1.45), 29);
  assert.equal(resolveLineHeightPx(18, 26), 26);
});

test("resolveHighlightSpan auto-calculates trimmed code span when charCount is omitted", () => {
  const line = "    self.grad += out.data * out.grad";
  const span = resolveHighlightSpan(line, { lineIndex: 4, startSec: 1, endSec: 5 });
  assert.deepEqual(span, { startChar: 4, charCount: 32 });
});

test("resolveHighlightSpan locates exact matchText substring when provided", () => {
  const line = "  out = Value(self.data + rhs.data, (self, rhs), '+')";
  const span = resolveHighlightSpan(line, {
    lineIndex: 2,
    startSec: 0,
    endSec: 3,
    matchText: "(self, rhs)",
  });
  assert.deepEqual(span, { startChar: 36, charCount: 11 });
});

test("resolveHighlightSpan preserves explicit startChar and charCount for backward compatibility", () => {
  const line = "  other = ensure_value(other)";
  const span = resolveHighlightSpan(line, {
    lineIndex: 1,
    startSec: 0,
    endSec: 3,
    startChar: 2,
    charCount: 27,
  });
  assert.deepEqual(span, { startChar: 2, charCount: 27 });
});

test("isCueActive adds sceneStartSec so global Whisper timestamps work inside Sequences", () => {
  assert.equal(isCueActive(5.0, 42.0, 48.0, 37.35), true);
  assert.equal(isCueActive(2.0, 42.0, 48.0, 37.35), false);
  assert.equal(isCueActive(10.0, 8.0, 12.0, 0), true);
});

test("resolveChapterBadgeColors returns high-contrast colors for dark and light themes", () => {
  assert.deepEqual(resolveChapterBadgeColors("light"), {
    counterColor: "#0F172A",
    subtitleColor: "#334155",
  });
  assert.deepEqual(resolveChapterBadgeColors("dark"), {
    counterColor: "#F8FAFC",
    subtitleColor: "#CBD5E1",
  });
});
