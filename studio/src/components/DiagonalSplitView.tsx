import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CodeCard, CodeLine, GreenHighlightBox } from "./CodeCard";
import { SpeechBubble } from "./FloatingWidgets";
import { NanaBackground } from "./NanaBackground";
import { MascotPose, NanaMascot } from "./NanaMascot";

interface DiagonalSplitViewProps {
  filename: string;
  lines: CodeLine[];
  highlights?: GreenHighlightBox[];
  questionText: string;
  pose?: MascotPose;
  rightExtra?: React.ReactNode;
}

/**
 * Clean unclipped CodeCard on the left with a subtle diagonal backdrop divider,
 * pairing with SpeechBubble + NanaMascot on the right.
 */
export const DiagonalSplitView: React.FC<DiagonalSplitViewProps> = ({
  filename,
  lines,
  highlights = [],
  questionText,
  pose = "thinking",
  rightExtra,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 110 } });

  return (
    <NanaBackground>
      {/* Subtle diagonal soft dark-tint polygon on left behind the unclipped CodeCard */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(112deg, rgba(15,23,42,0.08) 0%, rgba(15,23,42,0.05) 54%, rgba(255,255,255,0) 54.4%)",
          pointerEvents: "none",
        }}
      />

      {/* Left complete unclipped CodeCard */}
      <div
        style={{
          position: "absolute",
          left: 64,
          top: 0,
          bottom: 70,
          display: "flex",
          alignItems: "center",
          transform: `translateX(${(1 - enter) * -28}px)`,
          opacity: enter,
        }}
      >
        <CodeCard
          filename={filename}
          lines={lines}
          highlights={highlights}
          width={950}
          fontSize={24}
          lineHeight={42}
        />
      </div>

      {/* Right conceptual question + optional extra card + mascot */}
      <div
        style={{
          position: "absolute",
          right: 72,
          top: 110,
          display: "flex",
          flexDirection: "column",
          alignItems: "flex-end",
          gap: 24,
        }}
      >
        <SpeechBubble text={questionText} delaySec={0.35} maxWidth={540} />
        {rightExtra}
      </div>

      <div
        style={{
          position: "absolute",
          right: 115,
          bottom: 52,
        }}
      >
        <NanaMascot pose={pose} scale={1.15} />
      </div>
    </NanaBackground>
  );
};
