import React from "react";
import { AbsoluteFill, Still } from "remotion";
import { NanaBackground } from "./components/NanaBackground";
import { NanaMascot } from "./components/NanaMascot";

const StarterCanvas: React.FC = () => (
  <AbsoluteFill>
    <NanaBackground />
    <div style={{ position: "absolute", bottom: 40, right: 60 }}>
      <NanaMascot pose="thumbsup" scale={1} staticPose />
    </div>
  </AbsoluteFill>
);

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Still
        id="StarterCanvas"
        component={StarterCanvas}
        width={1920}
        height={1080}
      />
    </>
  );
};
