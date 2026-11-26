import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { InfoCard } from "./FloatingWidgets";
import { FONT_BENGALI, NanaBackground } from "./NanaBackground";

export interface GridCardItem {
  icon: React.ReactNode;
  title: string;
  body: string;
  delaySec?: number;
}

interface ProblemGridSlideProps {
  heading: string;
  topRow: GridCardItem[];
  bottomRow?: GridCardItem[];
}

/**
 * Mimics TechWorld with Nana's signature 3+2 white card summary grid.
 */
export const ProblemGridSlide: React.FC<ProblemGridSlideProps> = ({
  heading,
  topRow,
  bottomRow = [],
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const titleSpring = spring({ frame, fps, config: { damping: 16 } });

  return (
    <NanaBackground>
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          padding: "48px 72px 96px",
          gap: 36,
        }}
      >
        <div
          style={{
            fontFamily: FONT_BENGALI,
            fontSize: 48,
            fontWeight: 800,
            color: "#0F172A",
            textAlign: "center",
            opacity: titleSpring,
            transform: `translateY(${(1 - titleSpring) * 14}px)`,
            textShadow: "0 4px 18px rgba(15,23,42,0.08)",
          }}
        >
          {heading}
        </div>

        <div style={{ display: "flex", gap: 32, justifyContent: "center" }}>
          {topRow.map((item, idx) => (
            <InfoCard
              key={idx}
              icon={item.icon}
              title={item.title}
              body={item.body}
              delaySec={item.delaySec ?? 0.2 + idx * 0.3}
              width={topRow.length === 2 ? 440 : 350}
            />
          ))}
        </div>

        {bottomRow.length > 0 && (
          <div style={{ display: "flex", gap: 32, justifyContent: "center" }}>
            {bottomRow.map((item, idx) => (
              <InfoCard
                key={idx}
                icon={item.icon}
                title={item.title}
                body={item.body}
                delaySec={item.delaySec ?? 0.9 + idx * 0.3}
                width={380}
              />
            ))}
          </div>
        )}
      </div>
    </NanaBackground>
  );
};
