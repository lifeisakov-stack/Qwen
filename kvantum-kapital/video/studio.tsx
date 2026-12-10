// Квантум Капитал studio — the channel's own set from the shorts (episodes/japan/anim.html bg2 + floorAndDecor),
// adapted to 16:9: peach wall, wooden floor, chart poster, city window, floating coins; Roma & Tim big in frame.
import React from 'react';
import { staticFile } from 'remotion';
import { Roma, Tim, INK } from '../lib/QPerson';
import { W, H, FONT, ease, slam, Hud } from '../lib/World';

type Pose = { arms?: string; eyes?: string; mouth?: string; look?: number; holding?: string; facing?: 1 | -1; jump?: boolean };
export type PosterMode = 'q' | 'up' | 'down' | 'flat' | 'crash';

const POSTER: Record<PosterMode, { col: string; pts: string; lab: string }> = {
  q: { col: '#8A8FA3', pts: '20,120 70,100 120,110 170,90 220,96', lab: '?' },
  up: { col: '#22B573', pts: '20,150 70,140 110,120 150,80 190,45 225,20', lab: 'ЮЖНЫЕ МОРЯ ↑' },
  down: { col: '#E2553A', pts: '20,40 60,30 100,25 140,110 180,130 225,140', lab: 'ЮЖНЫЕ МОРЯ ↓' },
  flat: { col: '#8A8FA3', pts: '20,110 70,108 120,112 170,109 225,110', lab: '1720' },
  crash: { col: '#E2553A', pts: '20,140 60,120 100,60 130,22 160,90 190,130 225,145', lab: 'ПУЗЫРЬ 1720' },
};

const Poster: React.FC<{ mode: PosterMode }> = ({ mode }) => {
  const p = POSTER[mode];
  return (
    <g transform="translate(120 250)">
      <rect x={8} y={12} width={270} height={300} rx={18} fill="#000" opacity={0.08} />
      <rect width={270} height={300} rx={18} fill="#FFF8EF" stroke="#C99A6E" strokeWidth={10} />
      <text x={135} y={56} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={26} fill={p.col}>{p.lab}</text>
      <g transform="translate(16 90)">
        <line x1={10} y1={170} x2={235} y2={170} stroke="#D9C2A8" strokeWidth={4} />
        <polyline points={p.pts} fill="none" stroke={p.col} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
      </g>
    </g>
  );
};

const CityWindow: React.FC<{ f: number }> = ({ f }) => {
  const t = f / 30;
  const xs = [0, 30, 56, 150, 176, 206, 236, 262];
  const hs = [90, 140, 70, 120, 160, 80, 130, 100];
  return (
    <g transform="translate(1490 230)">
      <rect x={8} y={12} width={320} height={340} rx={20} fill="#000" opacity={0.08} />
      <rect width={320} height={340} rx={20} fill="#C99A6E" />
      <rect x={14} y={14} width={292} height={312} rx={10} fill="#FFE3C7" />
      <clipPath id="stWin"><rect x={14} y={14} width={292} height={312} rx={10} /></clipPath>
      <g clipPath="url(#stWin)">
        <circle cx={230} cy={100} r={48} fill="#FF7A6B" />
        {xs.map((x, k) => <rect key={k} x={x + 14} y={300 - hs[k]} width={26} height={hs[k]} fill="#F4B9A0" />)}
        {/* St Paul's dome */}
        <rect x={96} y={190} width={56} height={110} fill="#F4B9A0" />
        <path d="M 92 196 Q 124 120 156 196 Z" fill="#F4B9A0" />
        <rect x={120} y={112} width={8} height={28} fill="#F4B9A0" />
        <path d={`M 0 ${276 + Math.sin(t) * 2} L 320 ${276 + Math.sin(t) * 2}`} stroke="#E89A84" strokeWidth={5} />
        <g transform={`translate(${((t * 50) % 480) - 140} 0)`}>
          <path d="M 0 262 L 100 262 L 86 282 L 12 282 Z" fill="#fff" stroke="#C99A6E" strokeWidth={3} />
          <path d="M 48 262 V 200 L 86 250 Z" fill="#fff" stroke="#C99A6E" strokeWidth={3} />
        </g>
      </g>
      <line x1={160} y1={14} x2={160} y2={326} stroke="#C99A6E" strokeWidth={10} />
      <line x1={14} y1={160} x2={306} y2={160} stroke="#C99A6E" strokeWidth={10} />
    </g>
  );
};

const Coins: React.FC<{ f: number }> = ({ f }) => {
  const t = f / 30;
  return (
    <>
      {Array.from({ length: 12 }).map((_, k) => {
        const x = ((k * 173) % 1800) + 60;
        const sp = 22 + (k % 4) * 8;
        const y = 1000 - ((t * sp + k * 160) % 1150);
        const r = 18 + (k % 3) * 7;
        return (
          <g key={k} transform={`translate(${x} ${y}) rotate(${Math.sin(t + k) * 20})`} opacity={0.22}>
            <circle r={r} fill="#FFD23F" stroke="#C99A2E" strokeWidth={3} />
            <text y={r * 0.38} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={r * 1.1} fill="#C99A2E">£</text>
          </g>
        );
      })}
    </>
  );
};

export const StudioBg: React.FC<{ f: number; poster?: PosterMode }> = ({ f, poster = 'up' }) => {
  const t = f / 30;
  return (
    <g>
      <defs>
        <linearGradient id="stWall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFF1E2" />
          <stop offset="1" stopColor="#F9D9B8" />
        </linearGradient>
        <linearGradient id="stFloor" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ECC59D" />
          <stop offset="1" stopColor="#DDAE82" />
        </linearGradient>
      </defs>
      <rect x={-300} y={-300} width={W + 600} height={H + 600} fill="url(#stWall)" />
      <circle cx={960 + Math.sin(t * 0.3) * 20} cy={430} r={360} fill="#FDE2C6" opacity={0.8} />
      <circle cx={80 + Math.cos(t * 0.25) * 20} cy={760} r={260} fill="#FDE2C6" opacity={0.7} />
      <circle cx={1850} cy={180} r={200} fill="#FDE2C6" opacity={0.6} />
      <Coins f={f} />
      <Poster mode={poster} />
      <CityWindow f={f} />
      <rect x={-300} y={800} width={W + 600} height={40} fill="#E9BE93" />
      <rect x={-300} y={836} width={W + 600} height={H} fill="url(#stFloor)" />
      <rect x={-300} y={834} width={W + 600} height={8} fill="#C99A6E" />
      {Array.from({ length: 11 }).map((_, k) => (
        <line key={k} x1={k * 220 - 140} y1={842} x2={(k * 220 - 140 - 960) * 1.9 + 960} y2={1400} stroke="#C99A6E" strokeOpacity={0.25} strokeWidth={4} />
      ))}
    </g>
  );
};

// shorts-style card: white body, ink outline, coloured header strip
export const QCard: React.FC<{ x: number; y: number; w: number; h: number; head?: string; headC?: string; f: number; start: number; children?: React.ReactNode }> = ({
  x, y, w, h, head, headC = '#E2553A', f, start, children,
}) => {
  const k = ease(f, start, start + 8);
  if (k <= 0) return null;
  const s = Math.max(0.01, slam(f, start, 12));
  return (
    <g transform={`translate(${x} ${y + (1 - k) * -24}) scale(${s})`} opacity={k}>
      <rect x={-w / 2 + 5} y={-h / 2 + 8} width={w} height={h} rx={18} fill="#000" opacity={0.1} />
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={18} fill="#fff" stroke={INK} strokeWidth={5} />
      {head && (
        <g>
          <path d={`M ${-w / 2 + 18} ${-h / 2} H ${w / 2 - 18} Q ${w / 2} ${-h / 2} ${w / 2} ${-h / 2 + 18} V ${-h / 2 + 46} H ${-w / 2} V ${-h / 2 + 18} Q ${-w / 2} ${-h / 2} ${-w / 2 + 18} ${-h / 2} Z`} fill={headC} />
          <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={18} fill="none" stroke={INK} strokeWidth={5} />
          <text x={-w / 2 + 22} y={-h / 2 + 33} fontFamily={FONT} fontWeight={900} fontSize={22} fill="#fff" letterSpacing={2}>{head}</text>
        </g>
      )}
      <g transform={`translate(0 ${head ? 22 : 0})`}>{children}</g>
    </g>
  );
};

export const CardText: React.FC<{ text: string; sub?: string; size?: number; color?: string; subC?: string }> = ({ text, sub, size = 56, color = INK, subC = '#2E7BE6' }) => (
  <g>
    <text y={sub ? -4 : size * 0.36} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={size} fill={color}>{text}</text>
    {sub && <text y={size * 0.62} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={size * 0.46} fill={subC}>{sub}</text>}
  </g>
);

export const SubscribeBtn: React.FC<{ x: number; y: number; f: number; start: number }> = ({ x, y, f, start }) => {
  const p = ease(f, start, start + 10);
  if (p <= 0) return null;
  const pulse = 1 + 0.06 * Math.sin(f / 4);
  return (
    <g transform={`translate(${x} ${y}) scale(${p * pulse})`} opacity={p}>
      <rect x={-250} y={-52} width={500} height={104} rx={52} fill="#FF2D2D" stroke={INK} strokeWidth={6} />
      <path d="M -196 -20 L -162 0 L -196 20 Z" fill="#fff" />
      <text x={22} y={16} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={44} fill="#fff">ПОДПИШИСЬ</text>
    </g>
  );
};

export const Avatar: React.FC<{ x: number; y: number; r: number; id: string }> = ({ x, y, r, id }) => (
  <g transform={`translate(${x} ${y})`}>
    <clipPath id={id}><circle r={r} /></clipPath>
    <image href={staticFile('brand/avatar.jpg')} x={-r} y={-r} width={r * 2} height={r * 2} clipPath={`url(#${id})`} />
    <circle r={r} fill="none" stroke={INK} strokeWidth={6} />
  </g>
);

export const RX = 690, TX = 1230, HY = 1060, HS = 2.25;

// Roma & Tim big in the studio. pose B (after fraction `swap`) lets them react mid-line.
export const HostStudio: React.FC<{
  f: number; d: number; poster?: PosterMode; R?: Pose; T?: Pose; R2?: Pose; T2?: Pose; swap?: number; children?: React.ReactNode; over?: React.ReactNode;
}> = ({ f, d, poster = 'up', R = {}, T = {}, R2, T2, swap = 0.5, children, over }) => {
  const late = f > d * swap;
  const r = late && R2 ? { ...R, ...R2 } : R;
  const tt = late && T2 ? { ...T, ...T2 } : T;
  const jr = r.jump ? -Math.abs(Math.sin(f / 5)) * 26 : 0;
  const jt = tt.jump ? -Math.abs(Math.sin(f / 5 + 1)) * 26 : 0;
  return (
    <g>
      <StudioBg f={f} poster={poster} />
      <ellipse cx={RX} cy={HY + 4} rx={190} ry={22} fill="#7A4A22" opacity={0.12} />
      <ellipse cx={TX} cy={HY + 4} rx={190} ry={22} fill="#7A4A22" opacity={0.12} />
      {children}
      <Roma x={RX} y={HY + jr} frame={f} scale={HS} arms={r.arms ?? 'down'} eyes={r.eyes ?? 'normal'} mouth={r.mouth ?? 'smile'} look={r.look ?? 0.5} holding={r.holding} facing={r.facing ?? 1} />
      <Tim x={TX} y={HY + jt} frame={f} scale={HS} arms={tt.arms ?? 'down'} eyes={tt.eyes ?? 'normal'} mouth={tt.mouth ?? 'smile'} look={tt.look ?? -0.5} holding={tt.holding} facing={tt.facing ?? 1} />
      <Hud>{over}</Hud>
    </g>
  );
};
