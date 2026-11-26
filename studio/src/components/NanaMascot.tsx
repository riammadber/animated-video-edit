import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export type MascotPose = "coding" | "confused" | "thinking" | "thumbsup";

interface NanaMascotProps {
  pose: MascotPose;
  scale?: number;
  style?: React.CSSProperties;
  staticPose?: boolean;
}

/**
 * Clean flat-vector faceless developer mascot with Nana-style dark outlines & expressions.
 */
export const NanaMascot: React.FC<NanaMascotProps> = ({
  pose,
  scale = 1,
  style,
  staticPose = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = staticPose
    ? 1
    : spring({
        frame,
        fps,
        config: { damping: 16, stiffness: 120 },
      });
  const bob = staticPose ? 0 : Math.sin(frame / 18) * 3;
  const q1 = staticPose
    ? 0
    : interpolate((frame % 45) / 45, [0, 0.5, 1], [0, -6, 0]);
  const q2 = staticPose
    ? 0
    : interpolate(((frame + 15) % 45) / 45, [0, 0.5, 1], [0, -8, 0]);

  return (
    <div
      style={{
        transform: `scale(${scale * (0.92 + 0.08 * enter)}) translateY(${bob}px)`,
        opacity: enter,
        transformOrigin: "bottom center",
        filter: "drop-shadow(0 14px 24px rgba(15,23,42,0.14))",
        ...style,
      }}
    >
      <svg width="260" height="270" viewBox="0 0 260 270" fill="none">
        {/* Confused floating question marks */}
        {pose === "confused" && (
          <g>
            <text
              x="44"
              y={52 + q1}
              fill="#6366F1"
              stroke="#1E293B"
              strokeWidth="2"
              fontSize="36"
              fontWeight="900"
              fontFamily="Inter, sans-serif"
              transform="rotate(-14 44 52)"
            >
              ?
            </text>
            <text
              x="120"
              y={34 + q2}
              fill="#6366F1"
              stroke="#1E293B"
              strokeWidth="2"
              fontSize="42"
              fontWeight="900"
              fontFamily="Inter, sans-serif"
            >
              ?
            </text>
            <text
              x="196"
              y={54 + q1}
              fill="#6366F1"
              stroke="#1E293B"
              strokeWidth="2"
              fontSize="36"
              fontWeight="900"
              fontFamily="Inter, sans-serif"
              transform="rotate(14 196 54)"
            >
              ?
            </text>
          </g>
        )}

        {/* Thinking single question mark */}
        {pose === "thinking" && (
          <text
            x="206"
            y={74 + q1}
            fill="#0F172A"
            fontSize="44"
            fontWeight="900"
            fontFamily="Inter, sans-serif"
          >
            ?
          </text>
        )}

        {/* Hoodie / Torso */}
        <path
          d="M58 265 C58 205, 82 184, 130 184 C178 184, 202 205, 202 265 Z"
          fill="#1F4E5F"
          stroke="#1E293B"
          strokeWidth="4"
          strokeLinejoin="round"
        />
        {/* Hoodie collar */}
        <path
          d="M95 186 Q130 212 165 186"
          fill="#163B48"
          stroke="#1E293B"
          strokeWidth="3.5"
        />
        {/* Neck */}
        <rect
          x="114"
          y="156"
          width="32"
          height="34"
          rx="10"
          fill="#E9A978"
          stroke="#1E293B"
          strokeWidth="3.5"
        />

        {/* Hair back */}
        <ellipse
          cx="130"
          cy="104"
          rx="48"
          ry="50"
          fill="#2B242B"
          stroke="#1E293B"
          strokeWidth="3.5"
        />

        {/* Ears */}
        <circle
          cx="84"
          cy="118"
          r="10"
          fill="#E9A978"
          stroke="#1E293B"
          strokeWidth="3.5"
        />
        <circle
          cx="176"
          cy="118"
          r="10"
          fill="#E9A978"
          stroke="#1E293B"
          strokeWidth="3.5"
        />

        {/* Head */}
        <rect
          x="87"
          y="74"
          width="86"
          height="92"
          rx="42"
          fill="#F1B88B"
          stroke="#1E293B"
          strokeWidth="3.8"
        />

        {/* Hair front swoop */}
        <path
          d="M84 108 C84 68, 176 64, 176 108 C162 88, 138 86, 118 94 C104 99, 92 104, 84 108 Z"
          fill="#2B242B"
          stroke="#1E293B"
          strokeWidth="3.5"
          strokeLinejoin="round"
        />

        {/* Glasses */}
        <circle
          cx="110"
          cy="116"
          r="15"
          fill="rgba(255,255,255,0.22)"
          stroke="#1E293B"
          strokeWidth="3.5"
        />
        <circle
          cx="150"
          cy="116"
          r="15"
          fill="rgba(255,255,255,0.22)"
          stroke="#1E293B"
          strokeWidth="3.5"
        />
        <line
          x1="125"
          y1="116"
          x2="135"
          y2="116"
          stroke="#1E293B"
          strokeWidth="3.5"
        />

        {/* Eyes */}
        <circle cx="111" cy="116" r="4.2" fill="#1E293B" />
        <circle cx="151" cy="116" r="4.2" fill="#1E293B" />

        {/* Eyebrows */}
        {pose === "confused" ? (
          <>
            <path
              d="M97 96 Q110 91 122 97"
              stroke="#1E293B"
              strokeWidth="3.5"
              strokeLinecap="round"
            />
            <path
              d="M138 97 Q150 91 163 96"
              stroke="#1E293B"
              strokeWidth="3.5"
              strokeLinecap="round"
            />
          </>
        ) : (
          <>
            <path
              d="M98 97 Q110 94 121 97"
              stroke="#1E293B"
              strokeWidth="3.5"
              strokeLinecap="round"
            />
            <path
              d="M139 97 Q150 94 162 97"
              stroke="#1E293B"
              strokeWidth="3.5"
              strokeLinecap="round"
            />
          </>
        )}

        {/* Mouth */}
        {pose === "thumbsup" ? (
          <path
            d="M115 140 Q130 155 145 140 Z"
            fill="#FFFFFF"
            stroke="#1E293B"
            strokeWidth="3"
          />
        ) : pose === "confused" ? (
          <path
            d="M118 145 Q130 139 142 145"
            stroke="#1E293B"
            strokeWidth="3.5"
            strokeLinecap="round"
          />
        ) : (
          <path
            d="M118 142 Q130 150 142 142"
            stroke="#1E293B"
            strokeWidth="3.5"
            strokeLinecap="round"
          />
        )}

        {/* Pose-specific hands / laptop */}
        {(pose === "coding" || pose === "confused") && (
          <g>
            {/* Laptop */}
            <path
              d="M126 264 L144 196 L232 196 L216 264 Z"
              fill="#64748B"
              stroke="#1E293B"
              strokeWidth="3.5"
              strokeLinejoin="round"
            />
            <circle cx="182" cy="230" r="7" fill="#E2E8F0" />
            {/* Left hand */}
            {pose === "confused" ? (
              <path
                d="M72 200 C56 172, 62 126, 86 108"
                stroke="#F1B88B"
                strokeWidth="14"
                strokeLinecap="round"
              />
            ) : (
              <ellipse
                cx="106"
                cy="248"
                rx="16"
                ry="11"
                fill="#F1B88B"
                stroke="#1E293B"
                strokeWidth="3.2"
              />
            )}
          </g>
        )}

        {pose === "thinking" && (
          <g>
            <path
              d="M84 258 L108 205 L130 172"
              stroke="#F1B88B"
              strokeWidth="15"
              strokeLinecap="round"
            />
            <circle
              cx="132"
              cy="168"
              r="11"
              fill="#F1B88B"
              stroke="#1E293B"
              strokeWidth="3.2"
            />
          </g>
        )}

        {pose === "thumbsup" && (
          <g>
            <rect
              x="38"
              y="186"
              width="30"
              height="34"
              rx="10"
              fill="#F1B88B"
              stroke="#1E293B"
              strokeWidth="3.5"
            />
            <path
              d="M52 186 L52 160 C52 152, 66 152, 66 160 L66 186"
              fill="#F1B88B"
              stroke="#1E293B"
              strokeWidth="3.5"
            />
          </g>
        )}
      </svg>
    </div>
  );
};
