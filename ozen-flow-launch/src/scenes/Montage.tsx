import React from "react";
import { AbsoluteFill } from "remotion";
import { E, lerp, r, spring } from "../anim";
import { Aurora, C, Heart, Star } from "../components";
import { ADS, AdFace } from "./Turn";

// The tile wall: 1.7 s between the services and the logo. The three ads multiply into a wall of
// 45 frames that re-cut on every quarter-beat, then the wall implodes into the point the star
// is born from. m = seconds since the montage started.

const TW = 300;
const TH = 375;
const PX = 336;
const PY = 411;
const BEAT = 0.25;

const Icon: React.FC<{ kind: number }> = ({ kind }) => {
  if (kind === 0) return <Star size={96} />;
  if (kind === 1) return <div style={{ width: 84, height: 84, borderRadius: 42, border: `12px solid ${C.cream}`, boxSizing: "border-box" }} />;
  if (kind === 2) return <div style={{ width: 70, height: 70, borderRadius: 14, background: C.cream, transform: "rotate(45deg)" }} />;
  return <Heart size={92} />;
};

export const Montage: React.FC<{ m: number }> = ({ m }) => {
  const zk = spring(m, 0, 0.55, 0.9);
  const implode = r(m, 1.32, 1.7, 0, 1, E.in);
  const z = lerp(1, 0.4, zk) * (1 - implode);
  const gx = lerp(1300, 960, zk);
  const gy = lerp(540, 572, zk);
  const rot = lerp(0, -7, r(m, 0, 1.3, 0, 1, E.soft)) + 50 * implode;
  const b = Math.min(5, Math.floor(m / BEAT)); // which quarter-beat cut we're on
  const sinceBeat = m - b * BEAT;
  const hit = Math.exp(-sinceBeat * 18);

  const tiles: React.ReactNode[] = [];
  for (let row = -2; row <= 2; row++) {
    for (let col = -4; col <= 4; col++) {
      const centre = row === 0 && Math.abs(col) <= 1;
      const d = 0.025 * (Math.abs(col) + Math.abs(row));
      const s = centre ? 1 : spring(m, 0.04 + d, 0.36, 0.72);
      if (s <= 0.001) continue;
      const seed = col * 37 + row * 53 + b * 71;
      // the three ads become the centre row: same size, place, colour and copy on the first frame,
      // then they ease into tile shape as the wall grows around them
      const ad = centre ? ADS[col + 1] : null;
      const morph = ad ? r(m, 0.0, 0.24, 1, 0, E.inOut) : 0;
      const w = ad ? lerp(TW, ad.w, morph) : TW;
      const h = ad ? lerp(TH, ad.h, morph) : TH;
      const ox = ad ? (ad.x - 1300 - col * PX) * morph : 0;
      const first = ad && b === 0;
      const hue = first ? 0 : (((seed % 44) + 44) % 44) - 22; // stay inside the Ozen palette
      const rise = first ? 0.87 : 0.55 + (0.4 * (((seed % 5) + 5) % 5)) / 4;
      const kind = (((col + row + b) % 4) + 4) % 4;
      const beatScale = 1 - 0.07 * hit * (b > 0 ? 1 : 0);
      tiles.push(
        <div
          key={`${row}:${col}`}
          style={{
            position: "absolute",
            left: col * PX + ox - w / 2,
            top: row * PY - h / 2,
            width: w,
            height: h,
            borderRadius: 26,
            overflow: "hidden",
            transform: `scale(${s * beatScale})`,
            boxShadow: "0 30px 70px rgba(0,0,0,0.5)",
          }}
        >
          <div style={{ position: "absolute", inset: 0, filter: hue ? `hue-rotate(${hue}deg)` : undefined }}>
            <Aurora rise={rise} w={w} h={h} />
          </div>
          {ad && m < 0.25 && <AdFace w={ad.w} opacity={r(m, 0.03, 0.15, 1, 0, E.out)} />}
          <div
            style={{
              position: "absolute",
              inset: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              opacity: ad && b === 0 ? r(m, 0.1, 0.22, 0, 1, E.out) : 1,
              transform: ad && b === 0 ? `scale(${0.6 + 0.4 * spring(m, 0.1, 0.3, 0.7)})` : undefined,
            }}
          >
            <Icon kind={kind} />
          </div>
        </div>,
      );
    }
  }

  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: gx, top: gy, transform: `scale(${z}) rotate(${rot}deg)`, opacity: 1 - r(m, 1.55, 1.7, 0, 1, E.linear) }}>
        {tiles}
      </div>
    </AbsoluteFill>
  );
};
