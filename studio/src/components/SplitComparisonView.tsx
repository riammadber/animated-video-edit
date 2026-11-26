import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_BENGALI, NanaBackground } from "./NanaBackground";

interface SplitComparisonViewProps {
  topTitle?: string;
  left: React.ReactNode;
  right: React.ReactNode;
}

/**
 * Mimics TechWorld with Nana's vertical black divider comparison layout.
 */
export const SplitComparisonView: React.FC<SplitComparisonViewProps> = ({
  topTitle,
  left,
  right,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const lineGrow = spring({ frame, fps, config: { damping: 18, stiffness: 120 } });

  return (
    <NanaBackground>
      {topTitle && (
        <div
          style={{
            position: "absolute",
            top: 42,
            left: 0,
            right: 0,
            textAlign: "center",
            fontFamily: FONT_BENGALI,
            fontSize: 44,
            fontWeight: 800,
            color: "#0F172A",
            textShadow: "0 4px 16px rgba(15,23,42,0.08)",
            zIndex: 5,
          }}
        >
          {topTitle}
        </div>
      )}

      <AbsoluteFill style={{ flexDirection: "row", display: "flex" }}>
        <div
          style={{
            flex: 1,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            padding: "80px 48px",
          }}
        >
          {left}
        </div>

        {/* Center solid black divider bar (bounded clear of topTitle and bottom pills) */}
        <div
          style={{
            width: 8,
            borderRadius: 4,
            backgroundColor: "#0F172A",
            height: `${lineGrow * 62}%`,
            alignSelf: "center",
            marginTop: topTitle ? -8 : -20,
          }}
        />

        <div
          style={{
            flex: 1,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            padding: "80px 48px",
          }}
        >
          {right}
        </div>
      </AbsoluteFill>
    </NanaBackground>
  );
};
