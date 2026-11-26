import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_BENGALI } from "./NanaBackground";

export interface SubtitleCue {
  startSec: number;
  endSec: number;
  text: string;
}

export const SubtitleBar: React.FC<{ cues: SubtitleCue[] }> = ({ cues }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sec = frame / fps;

  const active = cues.find((c) => sec >= c.startSec && sec <= c.endSec);
  if (!active) return null;

  return (
    <div
      style={{
        position: "absolute",
        bottom: 26,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 50,
      }}
    >
      <div
        style={{
          backgroundColor: "rgba(15, 23, 42, 0.84)",
          color: "#F8FAFC",
          padding: "10px 28px",
          borderRadius: 14,
          fontFamily: FONT_BENGALI,
          fontSize: 25,
          fontWeight: 600,
          maxWidth: "82%",
          textAlign: "center",
          lineHeight: 1.4,
          boxShadow: "0 8px 24px rgba(0,0,0,0.22)",
          border: "1px solid rgba(255,255,255,0.12)",
        }}
      >
        {active.text}
      </div>
    </div>
  );
};
