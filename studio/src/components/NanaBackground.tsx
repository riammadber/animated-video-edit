import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { loadFont as loadHind } from "@remotion/google-fonts/HindSiliguri";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadMono } from "@remotion/google-fonts/JetBrainsMono";

const hind = loadHind("normal", { weights: ["400", "500", "600", "700"] });
const inter = loadInter("normal", { weights: ["400", "600", "700", "800"] });
const mono = loadMono("normal", { weights: ["400", "600", "700"] });

export const NANA_COLORS = {
  text: "#111827",
  subtext: "#374151",
  cardBg: "#FFFFFF",
  codeBg: "#1E1F24",
  neonGreen: "#22C55E",
  blue: "#2563EB",
  teal: "#0D9488",
  purple: "#7C3AED",
  orange: "#EA580C",
  shadow: "0 20px 50px rgba(15, 23, 42, 0.12)",
  deepShadow: "0 28px 70px rgba(15, 23, 42, 0.28)",
};

export const FONT_BENGALI = `${hind.fontFamily}, "Nirmala UI", "Noto Sans Bengali", sans-serif`;
export const FONT_SANS = `${inter.fontFamily}, ${hind.fontFamily}, "Nirmala UI", sans-serif`;
export const FONT_MONO = `${mono.fontFamily}, "Consolas", monospace`;

/**
 * 4-corner soft pastel radial gradient canvas matching TechWorld with Nana's signature backdrop.
 */
export const NanaBackground: React.FC<{ children?: React.ReactNode }> = ({
  children,
}) => {
  const frame = useCurrentFrame();
  const drift = interpolate(Math.sin(frame / 180), [-1, 1], [-2, 2]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#F5F7F6",
        backgroundImage: [
          `radial-gradient(circle at ${12 + drift}% ${15 - drift}%, rgba(196, 236, 228, 0.92) 0%, transparent 56%)`,
          `radial-gradient(circle at ${86 - drift}% ${14 + drift}%, rgba(251, 243, 212, 0.92) 0%, transparent 56%)`,
          `radial-gradient(circle at ${14 - drift}% ${86 + drift}%, rgba(247, 217, 200, 0.92) 0%, transparent 56%)`,
          `radial-gradient(circle at ${88 + drift}% ${88 - drift}%, rgba(194, 218, 250, 0.95) 0%, transparent 58%)`,
        ].join(", "),
        overflow: "hidden",
        fontFamily: FONT_BENGALI,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
