import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_BENGALI, NANA_COLORS } from "./NanaBackground";

export const WhitePill: React.FC<{
  children: React.ReactNode;
  delaySec?: number;
  style?: React.CSSProperties;
}> = ({ children, delaySec = 0, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({
    frame: Math.max(0, frame - Math.round(delaySec * fps)),
    fps,
    config: { damping: 16, stiffness: 140 },
  });

  return (
    <div
      style={{
        backgroundColor: "#FFFFFF",
        borderRadius: 14,
        padding: "10px 26px",
        boxShadow: NANA_COLORS.shadow,
        fontFamily: FONT_BENGALI,
        fontSize: 26,
        fontWeight: 700,
        color: "#0F172A",
        display: "inline-flex",
        alignItems: "center",
        gap: 10,
        opacity: s,
        transform: `translateY(${interpolate(s, [0, 1], [12, 0])}px) scale(${0.94 + 0.06 * s})`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const InfoCard: React.FC<{
  icon: React.ReactNode;
  title: string;
  body: string;
  delaySec?: number;
  width?: number;
  highlighted?: boolean;
}> = ({ icon, title, body, delaySec = 0, width = 340, highlighted = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({
    frame: Math.max(0, frame - Math.round(delaySec * fps)),
    fps,
    config: { damping: 16, stiffness: 130 },
  });

  return (
    <div
      style={{
        width,
        backgroundColor: "#FFFFFF",
        borderRadius: 22,
        padding: "24px 24px",
        boxShadow: NANA_COLORS.shadow,
        border: highlighted ? `4px solid ${NANA_COLORS.neonGreen}` : "4px solid transparent",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        textAlign: "center",
        gap: 12,
        opacity: s,
        transform: `translateY(${interpolate(s, [0, 1], [18, 0])}px) scale(${(0.94 + 0.06 * s) * (highlighted ? 1.03 : 1)})`,
      }}
    >
      <div
        style={{
          width: 66,
          height: 66,
          borderRadius: 18,
          backgroundColor: "#F1F5F9",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {icon}
      </div>
      <div
        style={{
          fontFamily: FONT_BENGALI,
          fontSize: 24,
          fontWeight: 700,
          color: "#0F172A",
          lineHeight: 1.3,
        }}
      >
        {title}
      </div>
      <div
        style={{
          fontFamily: FONT_BENGALI,
          fontSize: 19,
          fontWeight: 600,
          color: "#475569",
          lineHeight: 1.45,
        }}
      >
        {body}
      </div>
    </div>
  );
};

export const SpeechBubble: React.FC<{
  text: string;
  delaySec?: number;
  maxWidth?: number;
}> = ({ text, delaySec = 0.2, maxWidth = 500 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({
    frame: Math.max(0, frame - Math.round(delaySec * fps)),
    fps,
    config: { damping: 15, stiffness: 130 },
  });

  return (
    <div
      style={{
        position: "relative",
        maxWidth,
        backgroundColor: "#FFFFFF",
        border: "3px solid #1E293B",
        borderRadius: 20,
        padding: "20px 26px",
        boxShadow: NANA_COLORS.shadow,
        fontFamily: FONT_BENGALI,
        fontSize: 26,
        fontWeight: 700,
        color: "#0F172A",
        lineHeight: 1.45,
        opacity: s,
        transform: `scale(${0.9 + 0.1 * s})`,
      }}
    >
      {text}
      <div
        style={{
          position: "absolute",
          bottom: -15,
          right: 72,
          width: 24,
          height: 24,
          backgroundColor: "#FFFFFF",
          borderRight: "3px solid #1E293B",
          borderBottom: "3px solid #1E293B",
          transform: "rotate(45deg)",
        }}
      />
    </div>
  );
};
