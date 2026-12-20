import React, { CSSProperties } from "react";
import { AbsoluteFill } from "remotion";
import { C, label, ui, wordmark } from "../brand";
import { Device, Line, Photo, SCREEN_H, StatusBar, Tap } from "../components";
import { E, clamp01, mix, ramp, sp, useLayout, useT } from "../motion";
import TL from "../timeline.json";
import { PhotoWall, WALL } from "./Opening";

const T = TL.t;
const PANEL = "#1c1b21";
const LINE = "rgba(255,255,255,0.08)";

const Chip: React.FC<{ children: React.ReactNode; bg?: string; fg?: string; border?: string; style?: CSSProperties }> = ({
  children,
  bg = "transparent",
  fg = C.white,
  border,
  style,
}) => (
  <span
    style={{
      ...ui,
      display: "inline-block",
      padding: "5px 11px",
      borderRadius: 99,
      fontSize: 12.5,
      fontWeight: 600,
      background: bg,
      color: fg,
      border: border ? `1.5px solid ${border}` : "none",
      ...style,
    }}
  >
    {children}
  </span>
);

const CARDS = [
  { name: "Aaron T.", sports: [["Football", C.tag.football], ["Futsal", C.tag.track]], price: "S$35", what: "Team shoot from", photo: "kids-duel" },
  { name: "Nur H.", sports: [["Netball", C.tag.swimming], ["Track", C.tag.track]], price: "S$40", what: "Team shoot from", photo: "point-orange" },
  { name: "Marcus L.", sports: [["Basketball", C.tag.rugby], ["Rugby", C.tag.football]], price: "S$45", what: "Athlete shoot from", photo: "basketball" },
];

// ---------------------------------------------------------------- page 1: search
const SearchPage: React.FC<{ t: number }> = ({ t }) => {
  const word = "football";
  const n = Math.max(0, Math.min(word.length, Math.floor((t - T.typeStart) / 0.075) + 1));
  const typed = t < T.typeStart ? "" : word.slice(0, n);
  const caret = Math.floor(t * 2.4) % 2 === 0 || (t > T.typeStart && t < T.typeStart + 0.7);
  const pressed = 1 - 0.03 * clamp01(1 - Math.abs(t - T.tapCard) / 0.12);
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <StatusBar />
      <div style={{ height: 52, padding: "0 20px", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <span style={{ ...wordmark, fontSize: 30, color: C.white }}>OUTTAKES</span>
        <span style={{ ...ui, color: C.white, fontSize: 22 }}>☰</span>
      </div>
      <div style={{ ...ui, padding: "6px 20px 0", fontSize: 27, fontWeight: 750, color: C.white, letterSpacing: "-0.03em" }}>
        Find a photographer
      </div>
      <div
        style={{
          margin: "14px 20px 0",
          height: 50,
          borderRadius: 14,
          background: PANEL,
          border: `1.5px solid ${typed ? C.green : LINE}`,
          display: "flex",
          alignItems: "center",
          padding: "0 16px",
          gap: 10,
          ...ui,
          fontSize: 17,
          color: C.white,
        }}
      >
        <span style={{ opacity: 0.6 }}>⌕</span>
        <span style={{ opacity: typed ? 1 : 0.45 }}>{typed || "Search by sport"}</span>
        {caret && t > T.s4 + 0.3 ? <span style={{ width: 2, height: 22, background: C.green, marginLeft: -8 }} /> : null}
      </div>
      <div style={{ display: "flex", gap: 8, padding: "16px 20px 0" }}>
        <Chip bg={C.green} fg={C.ink}>
          Photography
        </Chip>
        <Chip border={LINE}>Videography</Chip>
        <Chip border={LINE}>Drone</Chip>
      </div>
      <div style={{ ...ui, padding: "18px 20px 10px", fontSize: 13, color: C.muted, opacity: sp(t, T.cards[0] - 0.1, 0.4) }}>
        Football · Lowest price first
      </div>
      <div style={{ padding: "0 16px", display: "flex", flexDirection: "column", gap: 12 }}>
        {CARDS.map((c, i) => {
          const p = sp(t, T.cards[i], 0.55);
          return (
            <div
              key={c.name}
              style={{
                height: 140,
                borderRadius: 18,
                background: PANEL,
                overflow: "hidden",
                display: "flex",
                opacity: clamp01(p * 1.6),
                transform: `translateY(${(1 - p) * 70}px) scale(${(i === 0 ? pressed : 1) * mix(0.96, 1, p)})`,
                boxShadow: i === 0 && t > T.tapCard - 0.1 ? `0 0 0 2px ${C.green}` : "none",
              }}
            >
              <div style={{ width: 122, height: 140, flexShrink: 0 }}>
                <Photo name={c.photo} />
              </div>
              <div style={{ padding: "14px 14px", display: "flex", flexDirection: "column", justifyContent: "space-between", flex: 1 }}>
                <div>
                  <div style={{ ...ui, fontSize: 19, fontWeight: 720, color: C.white }}>{c.name}</div>
                  <div style={{ display: "flex", gap: 6, marginTop: 8 }}>
                    {c.sports.map(([s, col]) => (
                      <Chip key={s} bg={col} fg={C.ink} style={{ fontSize: 11, padding: "3px 9px" }}>
                        {s}
                      </Chip>
                    ))}
                  </div>
                </div>
                <div style={{ ...ui, display: "flex", alignItems: "baseline", gap: 6 }}>
                  <span style={{ fontSize: 12, color: C.muted }}>{c.what}</span>
                  <span style={{ fontSize: 22, fontWeight: 800, color: C.green, letterSpacing: "-0.02em" }}>{c.price}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
      <Tap t={t} at={T.tapCard} x={200} y={392} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- page 2: profile, packages, date
const PACKAGES = [
  ["Team shoot", "2 hrs · edited team photos", "S$35"],
  ["Match coverage", "Full game · action shots", "S$70"],
  ["Athlete portraits", "1 hr · solo athlete", "S$45"],
];
const DATES = [
  ["FRI", "8"],
  ["SAT", "9"],
  ["SUN", "10"],
  ["SAT", "16"],
];
const ProfilePage: React.FC<{ t: number }> = ({ t }) => {
  const pkgOn = t >= T.tapPkg;
  const dateOn = t >= T.tapDate;
  const reqOn = t >= T.tapReq;
  const btnPress = 1 - 0.04 * clamp01(1 - Math.abs(t - T.tapReq) / 0.12);
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <div style={{ height: 214, position: "relative" }}>
        <Photo name="kids-duel" />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.45), transparent 40%, rgba(17,17,19,0.9))" }} />
        <div style={{ position: "absolute", top: 0, left: 0, right: 0 }}>
          <StatusBar />
        </div>
        <span style={{ ...ui, position: "absolute", top: 56, left: 18, color: C.white, fontSize: 26 }}>‹</span>
      </div>
      <div
        style={{
          position: "absolute",
          top: 168,
          left: 20,
          width: 84,
          height: 84,
          borderRadius: "50%",
          overflow: "hidden",
          border: `4px solid ${C.bg}`,
        }}
      >
        <Photo name="floodlight-profile" />
      </div>
      <div style={{ padding: "44px 20px 0" }}>
        <div style={{ ...ui, fontSize: 26, fontWeight: 760, color: C.white, letterSpacing: "-0.03em" }}>Aaron T.</div>
        <div style={{ ...ui, fontSize: 14, color: C.muted, marginTop: 4 }}>Football · Futsal · Rugby</div>
      </div>
      <div style={{ ...label, fontSize: 13, color: C.muted, padding: "22px 20px 10px" }}>PACKAGES</div>
      <div style={{ padding: "0 16px", display: "flex", flexDirection: "column", gap: 8 }}>
        {PACKAGES.map(([name, desc, price], i) => {
          const on = i === 0 && pkgOn;
          const pop = i === 0 ? sp(t, T.tapPkg, 0.35) : 0;
          return (
            <div
              key={name}
              style={{
                height: 58,
                borderRadius: 14,
                background: on ? "rgba(116,242,96,0.09)" : PANEL,
                border: `1.5px solid ${on ? C.green : "transparent"}`,
                display: "flex",
                alignItems: "center",
                padding: "0 14px",
                gap: 12,
                ...ui,
              }}
            >
              <span
                style={{
                  width: 22,
                  height: 22,
                  borderRadius: "50%",
                  border: `2px solid ${on ? C.green : "rgba(255,255,255,0.3)"}`,
                  background: on ? C.green : "transparent",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: C.ink,
                  fontSize: 13,
                  fontWeight: 900,
                  transform: `scale(${on ? mix(0.6, 1, pop) : 1})`,
                }}
              >
                {on ? "✓" : ""}
              </span>
              <span style={{ flex: 1 }}>
                <span style={{ display: "block", fontSize: 15.5, fontWeight: 680, color: C.white }}>{name}</span>
                <span style={{ display: "block", fontSize: 12, color: C.muted, marginTop: 2 }}>{desc}</span>
              </span>
              <span style={{ fontSize: 17, fontWeight: 800, color: on || i === 0 ? C.green : C.white }}>{price}</span>
            </div>
          );
        })}
      </div>
      <div style={{ ...label, fontSize: 13, color: C.muted, padding: "22px 20px 10px" }}>AVAILABILITY · JAN 2027</div>
      <div style={{ display: "flex", gap: 10, padding: "0 16px" }}>
        {DATES.map(([d, n], i) => {
          const on = i === 1 && dateOn;
          const pop = i === 1 ? sp(t, T.tapDate, 0.35) : 0;
          return (
            <div
              key={n}
              style={{
                width: 80,
                height: 66,
                borderRadius: 14,
                background: on ? C.green : PANEL,
                color: on ? C.ink : C.white,
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                ...ui,
                transform: `scale(${on ? mix(0.92, 1, pop) : 1})`,
              }}
            >
              <span style={{ fontSize: 11, fontWeight: 700, opacity: 0.7 }}>{d}</span>
              <span style={{ fontSize: 22, fontWeight: 800 }}>{n}</span>
            </div>
          );
        })}
      </div>
      <div
        style={{
          position: "absolute",
          left: 16,
          right: 16,
          bottom: 40,
          height: 58,
          borderRadius: 99,
          background: reqOn ? "#2a2930" : C.green,
          color: reqOn ? C.green : C.ink,
          opacity: dateOn ? 1 : 0.35,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          ...ui,
          fontSize: 17,
          fontWeight: 750,
          transform: `scale(${btnPress})`,
        }}
      >
        {reqOn ? "Requested ✓" : "Request booking  →"}
      </div>
      <Tap t={t} at={T.tapPkg} x={200} y={392} />
      <Tap t={t} at={T.tapDate} x={142} y={620} />
      <Tap t={t} at={T.tapReq} x={195} y={SCREEN_H - 69} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- notification + pay sheet
const Notification: React.FC<{ t: number }> = ({ t }) => {
  const pin = sp(t, T.notif, 0.5);
  const pout = ramp(t, T.sheet - 0.1, 0.3, E.in);
  if (pin <= 0 || pout >= 1) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: 52,
        left: 10,
        right: 10,
        height: 78,
        borderRadius: 22,
        background: "rgba(44,43,50,0.96)",
        boxShadow: "0 12px 30px rgba(0,0,0,0.4)",
        transform: `translateY(${(1 - pin) * -110 - pout * 110}px) scale(${mix(0.92, 1, pin)})`,
        display: "flex",
        alignItems: "center",
        gap: 12,
        padding: "0 14px",
        zIndex: 40,
        ...ui,
      }}
    >
      <div
        style={{
          width: 42,
          height: 42,
          borderRadius: 11,
          background: C.green,
          color: C.ink,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          ...wordmark,
          fontSize: 26,
        }}
      >
        O
      </div>
      <div style={{ flex: 1 }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13.5, fontWeight: 700, color: C.white }}>
          <span>Outtakes</span>
          <span style={{ fontWeight: 400, color: C.muted }}>now</span>
        </div>
        <div style={{ fontSize: 13.5, color: C.text, marginTop: 3, lineHeight: 1.25 }}>
          Aaron accepted your booking. Pay to confirm.
        </div>
      </div>
    </div>
  );
};

const PaySheet: React.FC<{ t: number }> = ({ t }) => {
  const p = sp(t, T.sheet, 0.6);
  if (p <= 0) return null;
  const paid = t >= T.paid;
  const draw = ramp(t, T.paid, 0.35, E.out);
  const press = 1 - 0.04 * clamp01(1 - Math.abs(t - T.tapPay) / 0.12);
  const row: CSSProperties = { display: "flex", justifyContent: "space-between", alignItems: "center", ...ui };
  return (
    <AbsoluteFill style={{ zIndex: 30 }}>
      <AbsoluteFill style={{ background: "rgba(0,0,0,0.55)", opacity: p }} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 470,
          borderRadius: "30px 30px 0 0",
          background: PANEL,
          transform: `translateY(${(1 - p) * 480}px)`,
          padding: "12px 20px 0",
        }}
      >
        <div style={{ width: 40, height: 5, borderRadius: 9, background: "rgba(255,255,255,0.25)", margin: "0 auto 18px" }} />
        <div style={{ ...ui, fontSize: 23, fontWeight: 760, color: C.white, letterSpacing: "-0.03em" }}>Confirm &amp; pay</div>
        <div style={{ ...row, marginTop: 18 }}>
          <span style={{ fontSize: 15.5, color: C.white, fontWeight: 650 }}>Team shoot</span>
          <span style={{ fontSize: 15.5, color: C.white }}>S$35.00</span>
        </div>
        <div style={{ ...ui, fontSize: 13, color: C.muted, marginTop: 4 }}>Sat 9 Jan · Aaron T.</div>
        <div style={{ height: 1, background: LINE, margin: "18px 0" }} />
        <div style={row}>
          <span style={{ fontSize: 17, color: C.white, fontWeight: 700 }}>Total</span>
          <span style={{ fontSize: 24, color: C.green, fontWeight: 800 }}>S$35.00</span>
        </div>
        <div
          style={{
            ...row,
            marginTop: 18,
            height: 56,
            borderRadius: 14,
            border: `1.5px solid ${C.green}`,
            background: "rgba(116,242,96,0.08)",
            padding: "0 14px",
          }}
        >
          <span style={{ display: "flex", alignItems: "center", gap: 10, fontSize: 15.5, fontWeight: 680, color: C.white }}>
            <span
              style={{
                width: 34,
                height: 24,
                borderRadius: 5,
                background: "#7c2a8c",
                color: C.white,
                fontSize: 8,
                fontWeight: 800,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              PAY
            </span>
            PayNow
          </span>
          <span
            style={{
              width: 22,
              height: 22,
              borderRadius: "50%",
              border: `6px solid ${C.green}`,
              boxSizing: "border-box",
            }}
          />
        </div>
        <div
          style={{
            marginTop: 22,
            height: 58,
            borderRadius: 99,
            background: C.green,
            color: C.ink,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 10,
            ...ui,
            fontSize: 17,
            fontWeight: 780,
            transform: `scale(${press})`,
          }}
        >
          {paid ? (
            <>
              <svg width="26" height="26" viewBox="0 0 26 26">
                <circle cx="13" cy="13" r="12" fill={C.ink} />
                <path
                  d="M7 13.5 L11.2 17.5 L19 9"
                  fill="none"
                  stroke={C.green}
                  strokeWidth="3"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeDasharray="20"
                  strokeDashoffset={20 * (1 - draw)}
                />
              </svg>
              Paid
            </>
          ) : (
            "Pay S$35.00"
          )}
        </div>
      </div>
      <Tap t={t} at={T.tapPay} x={195} y={688} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- page 3: team chat
const ALBUM = ["celebrate-run", "tackle-night", "team-talk", "celebrate-fists"];
const ChatPage: React.FC<{ t: number }> = ({ t }) => {
  const bubble = (at: number) => {
    const p = sp(t, at, 0.45);
    return { opacity: clamp01(p * 1.8), transform: `translateY(${(1 - p) * 26}px) scale(${mix(0.9, 1, p)})`, transformOrigin: "0 100%" };
  };
  return (
    <AbsoluteFill style={{ background: "#0d0d0f" }}>
      <StatusBar />
      <div
        style={{
          height: 64,
          display: "flex",
          alignItems: "center",
          gap: 12,
          padding: "0 16px",
          borderBottom: `1px solid ${LINE}`,
          ...ui,
        }}
      >
        <span style={{ color: C.white, fontSize: 26 }}>‹</span>
        <span
          style={{
            width: 40,
            height: 40,
            borderRadius: "50%",
            background: C.violet,
            color: C.white,
            fontSize: 13,
            fontWeight: 800,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          TFC
        </span>
        <span>
          <span style={{ display: "block", fontSize: 17, fontWeight: 700, color: C.white }}>Thunder FC</span>
          <span style={{ display: "block", fontSize: 12, color: C.muted }}>14 members</span>
        </span>
      </div>
      <div style={{ padding: "18px 14px", display: "flex", flexDirection: "column", gap: 10 }}>
        <div style={{ ...bubble(T.msg), alignSelf: "flex-start", maxWidth: 290 }}>
          <div style={{ ...ui, fontSize: 12, color: C.green, fontWeight: 700, margin: "0 0 4px 12px" }}>Aaron T. · photographer</div>
          <div
            style={{
              ...ui,
              background: "#26252c",
              color: C.white,
              fontSize: 15.5,
              padding: "10px 14px",
              borderRadius: "18px 18px 18px 6px",
            }}
          >
            Your photos from Saturday are up!
          </div>
        </div>
        <div style={{ position: "relative", alignSelf: "flex-start" }}>
          <div
            style={{
              width: 290,
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: 4,
              borderRadius: 18,
              overflow: "hidden",
            }}
          >
            {ALBUM.map((a, i) => {
              const p = sp(t, T.tiles[i], 0.5);
              return (
                <div
                  key={a}
                  style={{
                    height: 143,
                    overflow: "hidden",
                    opacity: clamp01(p * 2),
                    transform: `scale(${mix(0.82, 1, p)})`,
                    background: "#1c1b21",
                  }}
                >
                  <Photo name={a} />
                </div>
              );
            })}
          </div>
          <div style={{ position: "absolute", left: 10, bottom: -16, display: "flex", gap: 6 }}>
            {[
              ["🔥", "4"],
              ["🙌", "3"],
            ].map(([e, n], i) => {
              const p = sp(t, T.reacts[i], 0.4);
              return (
                <span
                  key={e}
                  style={{
                    ...ui,
                    fontSize: 14,
                    fontWeight: 700,
                    color: C.white,
                    background: "#2e2d35",
                    border: "2px solid #0d0d0f",
                    borderRadius: 99,
                    padding: "3px 9px",
                    opacity: clamp01(p * 2),
                    transform: `scale(${mix(0.5, 1, p)})`,
                  }}
                >
                  {e} {n}
                </span>
              );
            })}
          </div>
        </div>
        <div style={{ ...bubble(T.reply), alignSelf: "flex-start", marginTop: 22 }}>
          <div style={{ ...ui, fontSize: 12, color: C.tag.track, fontWeight: 700, margin: "0 0 4px 12px" }}>Jun</div>
          <div
            style={{
              ...ui,
              background: "#26252c",
              color: C.white,
              fontSize: 15.5,
              padding: "10px 14px",
              borderRadius: "18px 18px 18px 6px",
            }}
          >
            these are insane 🔥
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- scene
export const Booking: React.FC = () => {
  const t = useT();
  const { W, H, portrait } = useLayout();

  const enterP = sp(t, T.s4, 1.0);
  const toProfile = sp(t, T.profile, 0.5);
  const toChat = sp(t, T.s5, 0.6);
  const through = ramp(t, T.wall, 0.55, E.in);
  const wallP = sp(t, T.wall, 1.1);
  const drift = ramp(t, T.wall, T.s6 - T.wall, (x) => x);

  const phoneH = portrait ? 820 : 920;
  const cx = portrait ? W / 2 : mix(W * 0.72, W * 0.8, toChat);
  const cy = portrait ? 440 + phoneH / 2 : H / 2;
  const labelSize = portrait ? 120 : 150;
  const teamSize = portrait ? 108 : 130;

  const box: CSSProperties = portrait
    ? { position: "absolute", left: 70, right: 70, top: 290 }
    : { position: "absolute", left: 130, top: 0, bottom: 0, display: "flex", flexDirection: "column", justifyContent: "center" };

  return (
    <AbsoluteFill>
      {/* soft green stage light behind the device */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(${portrait ? "70% 40%" : "40% 60%"} at ${(cx / W) * 100}% ${(cy / H) * 100}%, rgba(116,242,96,0.16) 0%, rgba(90,85,211,0.10) 45%, transparent 75%)`,
          opacity: enterP * (1 - wallP),
        }}
      />

      {/* the photo wall the album opens into */}
      {wallP > 0 ? (
        <AbsoluteFill style={{ opacity: clamp01(wallP * 1.5), transform: `scale(${mix(1.25, 1, wallP) * mix(1, 1.05, drift)})` }}>
          <PhotoWall p={1} names={[...WALL].reverse()} endScale={1.0} />
          <AbsoluteFill
            style={{
              background: portrait
                ? "linear-gradient(180deg, rgba(10,10,12,0.9) 0%, rgba(10,10,12,0.55) 34%, rgba(10,10,12,0.15) 60%)"
                : "linear-gradient(90deg, rgba(10,10,12,0.9) 0%, rgba(10,10,12,0.55) 40%, rgba(10,10,12,0.1) 75%)",
            }}
          />
        </AbsoluteFill>
      ) : null}

      {through < 1 ? (
        <div
          style={{
            position: "absolute",
            left: cx,
            top: cy,
            perspective: 1800,
            transform: `translate(-50%, -50%) translateY(${(1 - enterP) * (portrait ? 900 : 700)}px) scale(${mix(1, 3.2, through)})`,
            transformOrigin: "50% 40%",
            opacity: 1 - through,
          }}
        >
          <div style={{ transform: `rotateX(${(1 - enterP) * 28}deg) rotateY(${portrait ? 0 : (1 - enterP) * -14}deg)` }}>
            <Device h={phoneH}>
              <AbsoluteFill style={{ transform: `translateX(${-toProfile * 30}%)`, filter: `brightness(${1 - toProfile * 0.5})` }}>
                <SearchPage t={t} />
              </AbsoluteFill>
              {toProfile > 0 ? (
                <AbsoluteFill style={{ transform: `translateX(${(1 - toProfile) * 100}%)`, boxShadow: "-20px 0 40px rgba(0,0,0,0.4)" }}>
                  <ProfilePage t={t} />
                  <PaySheet t={t} />
                </AbsoluteFill>
              ) : null}
              <Notification t={t} />
              {toChat > 0 ? (
                <AbsoluteFill style={{ transform: `translateY(${(1 - toChat) * 100}%)`, zIndex: 60 }}>
                  <ChatPage t={t} />
                </AbsoluteFill>
              ) : null}
            </Device>
          </div>
        </div>
      ) : null}

      <div style={box}>
        <Line t={t} tin={T.typeStart - 0.1} tout={T.profile - 0.05} size={labelSize}>
          SEARCH.
        </Line>
      </div>
      <div style={box}>
        <Line t={t} tin={T.profile + 0.08} tout={T.notif + 0.1} size={labelSize}>
          BOOK.
        </Line>
      </div>
      <div style={box}>
        <Line t={t} tin={T.notif + 0.25} tout={T.s5 - 0.05} size={labelSize} color={C.green}>
          PAY.
        </Line>
      </div>
      <div style={box}>
        <Line t={t} tin={T.yourTeam} tout={T.s6 - 0.2} size={teamSize}>
          YOUR TEAM,
        </Line>
        <Line t={t} tin={T.shotProperly} tout={T.s6 - 0.18} size={teamSize} color={C.green}>
          SHOT
        </Line>
        <Line t={t} tin={T.shotProperly + 0.12} tout={T.s6 - 0.16} size={teamSize} color={C.green}>
          PROPERLY.
        </Line>
      </div>
    </AbsoluteFill>
  );
};
