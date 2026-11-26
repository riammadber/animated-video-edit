import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_BENGALI, FONT_SANS, NANA_COLORS } from "./NanaBackground";
import { resolveChapterBadgeColors } from "./codeCardHelpers";

interface ChapterBadgeProps {
  icon: React.ReactNode;
  counterText: string;
  pillTitle: string;
  subtitle?: string;
  subtitleDelaySec?: number;
  theme?: "light" | "dark";
}

/**
 * Mimics TechWorld with Nana's signature chapter title card:
 * White rounded square icon badge -> large crisp number -> white pill label.
 */
export const ChapterBadge: React.FC<ChapterBadgeProps> = ({
  icon,
  counterText,
  pillTitle,
  subtitle,
  subtitleDelaySec = 0.4,
  theme = "light",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { counterColor, subtitleColor } = resolveChapterBadgeColors(theme);

  const iconSpring = spring({ frame, fps, config: { damping: 14 } });
  const textSpring = spring({ frame: Math.max(0, frame - 6), fps, config: { damping: 16 } });
  const pillSpring = spring({ frame: Math.max(0, frame - 12), fps, config: { damping: 16 } });
  const subtitleSpring = spring({
    frame: Math.max(0, frame - Math.round(subtitleDelaySec * fps)),
    fps,
    config: { damping: 16 },
  });
  const idlePulse = 1 + 0.025 * Math.sin(frame * 0.08);

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 22,
      }}
    >
      <div
        style={{
          width: 118,
          height: 118,
          borderRadius: 24,
          backgroundColor: "#FFFFFF",
          boxShadow: NANA_COLORS.shadow,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          transform: `scale(${iconSpring * idlePulse})`,
          opacity: iconSpring,
        }}
      >
        {icon}
      </div>

      <div
        style={{
          fontFamily: FONT_SANS,
          fontSize: 58,
          fontWeight: 800,
          color: counterColor,
          letterSpacing: "0.06em",
          opacity: textSpring,
          transform: `translateY(${interpolate(textSpring, [0, 1], [16, 0])}px)`,
        }}
      >
        {counterText}
      </div>

      <div
        style={{
          backgroundColor: "#FFFFFF",
          borderRadius: 16,
          padding: "14px 36px",
          boxShadow: NANA_COLORS.shadow,
          fontFamily: FONT_BENGALI,
          fontSize: 38,
          fontWeight: 700,
          color: "#0F172A",
          opacity: pillSpring,
          transform: `scale(${0.92 + 0.08 * pillSpring})`,
        }}
      >
        {pillTitle}
      </div>

      {subtitle && (
        <div
          style={{
            fontFamily: FONT_BENGALI,
            fontSize: 24,
            fontWeight: 500,
            color: subtitleColor,
            opacity: subtitleSpring,
            transform: `translateY(${interpolate(subtitleSpring, [0, 1], [10, 0])}px)`,
          }}
        >
          {subtitle}
        </div>
      )}
    </div>
  );
};
