import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_MONO, FONT_SANS, NANA_COLORS } from "./NanaBackground";
import {
  isCueActive,
  resolveHighlightSpan,
  resolveLineHeightPx,
} from "./codeCardHelpers";

export interface CodeLine {
  tokens: Array<{ text: string; color?: string }>;
  revealAtSec?: number;
}

export interface GreenHighlightBox {
  lineIndex: number;
  startSec: number;
  endSec: number;
  leftPercent?: number;
  widthPercent?: number;
  startChar?: number;
  charCount?: number;
  matchText?: string;
}

interface CodeCardProps {
  filename: string;
  lines: CodeLine[];
  highlights?: GreenHighlightBox[];
  width?: number;
  fontSize?: number;
  lineHeight?: number;
  sceneStartSec?: number;
  outputLines?: Array<{ text: string; revealAtSec: number; color?: string }>;
  outputHighlights?: Array<{ outputIndex: number; startSec: number; endSec: number }>;
}

/**
 * Floating macOS-style dark code editor card with progressive line reveal
 * and Nana's signature neon-green rounded focus highlight box.
 */
export const CodeCard: React.FC<CodeCardProps> = ({
  filename,
  lines,
  highlights = [],
  width = 880,
  fontSize = 23,
  lineHeight = 38,
  sceneStartSec = 0,
  outputLines = [],
  outputHighlights = [],
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sec = frame / fps;
  const effectiveSec = sec + sceneStartSec;
  const resolvedLineHeight = resolveLineHeightPx(fontSize, lineHeight);

  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 120 } });

  return (
    <div
      style={{
        width,
        backgroundColor: NANA_COLORS.codeBg,
        borderRadius: 20,
        boxShadow: NANA_COLORS.deepShadow,
        border: "1px solid rgba(255,255,255,0.08)",
        overflow: "hidden",
        transform: `translateY(${interpolate(enter, [0, 1], [24, 0])}px) scale(${0.96 + 0.04 * enter})`,
        opacity: enter,
      }}
    >
      {/* Window chrome */}
      <div
        style={{
          height: 44,
          backgroundColor: "#282A30",
          display: "flex",
          alignItems: "center",
          padding: "0 18px",
          borderBottom: "1px solid rgba(255,255,255,0.06)",
          position: "relative",
        }}
      >
        <div style={{ display: "flex", gap: 9 }}>
          <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#FF5F56" }} />
          <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#FFBD2E" }} />
          <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#27C93F" }} />
        </div>
        <div
          style={{
            position: "absolute",
            left: "50%",
            transform: "translateX(-50%)",
            fontFamily: FONT_SANS,
            fontSize: 15,
            fontWeight: 600,
            color: "#CBD5E1",
          }}
        >
          {filename}
        </div>
      </div>

      {/* Code area */}
      <div
        style={{
          padding: "22px 26px",
          fontFamily: FONT_MONO,
          fontSize,
          lineHeight: `${resolvedLineHeight}px`,
          position: "relative",
        }}
      >
        {lines.map((line, idx) => {
          const reveal = line.revealAtSec ?? sceneStartSec;
          const opacity = interpolate(effectiveSec, [reveal, reveal + 0.28], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          const xOffset = interpolate(effectiveSec, [reveal, reveal + 0.28], [10, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });

          const activeHighlight = highlights.find(
            (h) => h.lineIndex === idx && isCueActive(sec, h.startSec, h.endSec, sceneStartSec)
          );
          const lineText = line.tokens.map((t) => t.text).join("");
          const resolvedSpan = activeHighlight
            ? resolveHighlightSpan(lineText, activeHighlight)
            : null;

          return (
            <div
              key={idx}
              style={{
                display: "flex",
                alignItems: "center",
                position: "relative",
                minHeight: resolvedLineHeight,
                opacity,
                transform: `translateX(${xOffset}px)`,
              }}
            >
              <span
                style={{
                  width: 38,
                  color: "#64748B",
                  fontSize: fontSize * 0.78,
                  userSelect: "none",
                  textAlign: "right",
                  marginRight: 20,
                }}
              >
                {idx + 1}
              </span>

              <div style={{ position: "relative", whiteSpace: "pre", flex: 1 }}>
                {activeHighlight && (
                  <div
                    style={{
                      position: "absolute",
                      top: -2,
                      bottom: -2,
                      left:
                        resolvedSpan !== null
                          ? `calc(${resolvedSpan.startChar}ch - 8px)`
                          : `${activeHighlight.leftPercent ?? 0}%`,
                      width:
                        resolvedSpan !== null
                          ? `calc(${resolvedSpan.charCount}ch + 16px)`
                          : `${activeHighlight.widthPercent ?? 96}%`,
                      border: `3.5px solid ${NANA_COLORS.neonGreen}`,
                      borderRadius: 10,
                      backgroundColor: "rgba(34, 197, 94, 0.14)",
                      boxShadow: "0 0 18px rgba(34, 197, 94, 0.35)",
                      pointerEvents: "none",
                    }}
                  />
                )}
                {line.tokens.map((tok, tIdx) => (
                  <span key={tIdx} style={{ color: tok.color ?? "#E2E8F0" }}>
                    {tok.text}
                  </span>
                ))}
              </div>
            </div>
          );
        })}

        {outputLines.length > 0 && (
          <div
            style={{
              marginTop: 16,
              paddingTop: 14,
              borderTop: "1px dashed rgba(148, 163, 184, 0.25)",
            }}
          >
            {outputLines.map((out, oIdx) => {
              const op = interpolate(effectiveSec, [out.revealAtSec, out.revealAtSec + 0.25], [0, 1], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              });
              const activeOutHl = outputHighlights.find(
                (h) => h.outputIndex === oIdx && isCueActive(sec, h.startSec, h.endSec, sceneStartSec)
              );
              return (
                <div
                  key={oIdx}
                  style={{
                    position: "relative",
                    color: out.color ?? "#4ADE80",
                    fontSize: fontSize * 0.88,
                    lineHeight: `${resolvedLineHeight}px`,
                    opacity: op,
                    marginLeft: 48,
                    padding: "2px 14px",
                    whiteSpace: "pre",
                    borderRadius: 10,
                    border: activeOutHl ? `3.5px solid ${NANA_COLORS.neonGreen}` : "3.5px solid transparent",
                    backgroundColor: activeOutHl ? "rgba(34, 197, 94, 0.14)" : "transparent",
                    boxShadow: activeOutHl ? "0 0 18px rgba(34, 197, 94, 0.35)" : "none",
                  }}
                >
                  {out.text}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
