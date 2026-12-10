// Квантум Капитал character rig (port of kvantum-kapital/episodes/japan/anim.html person()) with a kit-compatible API.
// Big round peach head, ink outline, hoodie heroes Roma (green) and Tim (purple); period variants: coat + wig/tricorn, dress.
import React from 'react';

export const INK = '#1F1D2B';
export const SKINS = ['#F2C9A0', '#E0AE84', '#C98B5E', '#F5D3B3', '#A86E4A'];
const SK2 = '#E0AE84';

export type QHair = 'spiky' | 'flat' | 'wig' | 'bun' | 'curly' | 'short' | 'none';
export type QArms = 'down' | 'up' | 'wave' | 'hold' | 'cheer' | 'point' | 'forward' | 'hips' | 'run' | 'chin' | 'chest' | 'bat';
export type QProps = {
  x: number;
  y: number;
  frame: number;
  scale?: number;
  facing?: 1 | -1;
  arms?: QArms | string;
  mouth?: string;
  eyes?: string;
  look?: number;
  phase?: number;
  walk?: number;
  run?: boolean;
  bob?: boolean;
  // look
  body?: 'hoodie' | 'coat' | 'dress';
  shirt?: string; // hoodie / coat / dress colour
  shirtD?: string;
  pants?: string;
  shoe?: string;
  hair?: QHair | string;
  hairTint?: string;
  wig?: string;
  tricorn?: string;
  skin?: string;
  crown?: boolean;
  sweat?: boolean;
  holding?: string;
  opacity?: number;
  old?: boolean;
  dress?: boolean;
  [k: string]: any;
};

const K = 0.345; // unit → kit pixel scale (kit Person ≈ 320 px tall at scale 1)
const st = { stroke: INK, strokeWidth: 6, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const };

const hexMix = (a: string, b: string, k: number) => {
  const h = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
  const A = h(a), B = h(b);
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, '0')).join('');
};
const dk = (c: string, k = 0.22) => hexMix(c.length === 4 ? '#' + c[1] + c[1] + c[2] + c[2] + c[3] + c[3] : c, '#000000', k);

export const QPerson: React.FC<QProps> = (p) => {
  const {
    x, y, frame, scale = 1, facing = 1, arms = 'down', mouth = 'flat', eyes = 'normal', look, phase = 0, walk = 0, run, bob = true,
    shirt = '#22B573', pants = '#26315C', shoe = '#24222E', hairTint, wig, tricorn, crown, sweat, holding, opacity = 1,
  } = p;
  const body = p.body ?? (p.dress ? 'dress' : 'hoodie');
  const SK = p.skin && p.skin.startsWith('#') && p.skin !== '#15131c' ? p.skin : SKINS[0];
  const hair = (wig ? 'wig' : p.hair === 'grey' ? 'flat' : p.hair ?? (tricorn ? 'short' : 'flat')) as QHair;
  const hairC = wig ?? (p.hair === 'grey' || p.old ? '#DCD8D0' : hairTint ?? '#1E1A2E');
  const shirtD = p.shirtD ?? dk(shirt);
  const t = frame + phase * 37;
  const moving = walk > 0;
  const ph = t * (run ? 0.42 : 0.26) * walk;
  const bobY = moving ? -Math.abs(Math.sin(ph)) * (run ? 30 : 14) : bob ? Math.sin(t / 22) * 5 : 0;
  const legL = moving ? Math.max(0, Math.sin(ph)) * (run ? 60 : 30) : 0;
  const legR = moving ? Math.max(0, -Math.sin(ph)) * (run ? 60 : 30) : 0;

  // ---------------- face
  const blink = ((t + phase * 91) % 110) < 5;
  const lx = (look ?? 0.4) * 16 * facing;
  const shock = eyes === 'wide';
  const closed = eyes === 'closed' || eyes === 'sleep' || blink;
  const angry = eyes === 'angry';
  const sad = mouth === 'sad';
  const face = (
    <g>
      {[-62, 62].map((ex, i) => (
        <g key={i}>
          {closed ? (
            <path d={`M${ex - 34} -8 Q${ex} 14 ${ex + 34} -8`} stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" />
          ) : (
            <>
              <ellipse cx={ex} cy={-10} rx={40} ry={shock ? 48 : 42} fill="#fff" {...st} />
              {eyes === 'hearts' ? (
                <path d={`M${ex + lx * 0.4} ${8} C${ex - 34 + lx * 0.4} -12 ${ex - 14 + lx * 0.4} -40 ${ex + lx * 0.4} -22 C${ex + 14 + lx * 0.4} -40 ${ex + 34 + lx * 0.4} -12 ${ex + lx * 0.4} 8 Z`} fill="#FF3D6E" />
              ) : (
                <>
                  <circle cx={ex + lx} cy={-10} r={shock ? 12 : 20} fill={INK} />
                  <circle cx={ex + lx + 7} cy={-17} r={6} fill="#fff" />
                </>
              )}
            </>
          )}
          <path
            d={`M${ex - 36} ${-74 + (angry ? (i ? -10 : 10) : sad ? (i ? 10 : -10) : 0) + (shock ? -10 : 0)} Q${ex} ${-88 + (shock ? -10 : 0)} ${ex + 36} ${-74 - (angry ? (i ? -10 : 10) : sad ? (i ? 10 : -10) : 0) + (shock ? -10 : 0)}`}
            stroke={INK} strokeWidth={12} fill="none" strokeLinecap="round"
          />
        </g>
      ))}
      <path d="M-6 38 q10 12 0 18" stroke={SK2} strokeWidth={5} fill="none" strokeLinecap="round" />
      <ellipse cx={-95} cy={50} rx={26} ry={14} fill="#F59A8B" opacity={0.35} />
      <ellipse cx={95} cy={50} rx={26} ry={14} fill="#F59A8B" opacity={0.35} />
      {(mouth === 'flat' || mouth === 'none') && <path d="M-40 82 Q0 92 40 80" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />}
      {mouth === 'smile' && <path d="M-48 72 Q0 118 48 72" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />}
      {mouth === 'grin' && (
        <>
          <path d="M-50 70 Q0 140 50 70 Z" fill="#5B1F2B" {...st} />
          <ellipse cx={4} cy={102} rx={22} ry={11} fill="#F08A97" />
        </>
      )}
      {mouth === 'o' && <ellipse cx={0} cy={88} rx={24} ry={30} fill="#5B1F2B" {...st} />}
      {mouth === 'sad' && <path d="M-40 96 q13 -14 26 -4 t26 0 t26 6" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />}
      {mouth === 'smirk' && <path d="M-36 86 Q10 96 46 68" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />}
      {sweat && <path d={`M150 ${-70 + ((t * 1.5) % 30)} q-22 34 0 46 q22 -12 0 -46z`} fill="#7CC8F5" {...st} />}
    </g>
  );

  // ---------------- hair
  const curl = (cx: number, cy: number, r: number, k: number) => <circle key={k} cx={cx} cy={cy} r={r} fill={hairC} {...st} />;
  const hairBack =
    hair === 'wig' ? (
      <g>
        <path d="M-175 -40 Q-215 120 -190 250 Q0 290 190 250 Q215 120 175 -40 Z" fill={dk(hairC, 0.1)} {...st} />
        {[-1, 1].map((s) => [0, 1, 2, 3, 4].map((k) => curl(s * (172 - (k % 2) * 14), -10 + k * 58, 44, s * 10 + k)))}
      </g>
    ) : hair === 'curly' ? (
      <g>{Array.from({ length: 9 }).map((_, k) => curl(Math.cos((k / 8) * Math.PI) * 165, -40 + Math.sin((k / 8) * Math.PI) * -120 + 60, 52, k))}</g>
    ) : null;
  const hairFront =
    hair === 'spiky' ? (
      <path d="M-150 -10 L-158 -90 L-132 -78 L-138 -150 L-96 -120 L-80 -190 L-44 -140 L-10 -205 L18 -146 L60 -192 L76 -128 L126 -158 L118 -96 L160 -100 L150 -10 Q140 -110 60 -112 Q0 -96 -60 -112 Q-140 -110 -150 -10Z" fill={hairC} {...st} />
    ) : hair === 'flat' ? (
      <g>
        <path d="M-152 0 Q-170 -160 0 -168 Q170 -160 152 0 Q150 -90 90 -104 Q0 -120 -90 -104 Q-150 -90 -152 0Z" fill={hairC} {...st} />
        <path d="M-30 -150 Q20 -158 60 -146" stroke="#fff" strokeOpacity={0.25} strokeWidth={8} fill="none" strokeLinecap="round" />
      </g>
    ) : hair === 'short' ? (
      <path d="M-148 -20 Q-160 -150 0 -158 Q160 -150 148 -20 Q130 -100 0 -110 Q-130 -100 -148 -20Z" fill={hairC} {...st} />
    ) : hair === 'wig' ? (
      <g>
        {[-120, -70, -22, 26, 74, 122].map((cx, k) => curl(cx, -128 + Math.abs(cx) * 0.35, k === 2 || k === 3 ? 50 : 44, 100 + k))}
        <path d="M-60 -170 q20 -14 40 0 M20 -170 q20 -14 40 0" stroke="#fff" strokeOpacity={0.5} strokeWidth={7} fill="none" strokeLinecap="round" />
      </g>
    ) : hair === 'bun' ? (
      <g>
        <circle cx={0} cy={-185} r={58} fill={hairC} {...st} />
        <path d="M-152 0 Q-170 -160 0 -168 Q170 -160 152 0 Q150 -90 90 -104 Q0 -120 -90 -104 Q-150 -90 -152 0Z" fill={hairC} {...st} />
      </g>
    ) : hair === 'curly' ? (
      <g>{[-110, -55, 0, 55, 110].map((cx, k) => curl(cx, -130 + Math.abs(cx) * 0.3, 48, 200 + k))}</g>
    ) : null;

  // ---------------- arms (body coords: neck at y=200, feet at 760)
  const armSet = (a: string): [string, string] => {
    switch (a) {
      case 'up': case 'cheer': return ['up', 'up'];
      case 'wave': return ['down', Math.sin(t / 5) > 0 ? 'up' : 'wave2'];
      case 'hold': return ['down', 'chest'];
      case 'point': return ['down', 'point'];
      case 'forward': return ['forward', 'forward'];
      case 'hips': return ['hip', 'hip'];
      case 'chin': return ['down', 'chin'];
      case 'chest': return ['chest', 'chest'];
      case 'run': return [moving ? (Math.sin(ph) > 0 ? 'fwd1' : 'back1') : 'down', moving ? (Math.sin(ph) > 0 ? 'back1' : 'fwd1') : 'down'];
      default: return ['down', 'down'];
    }
  };
  const [aL, aR] = armSet(String(arms));
  const arm = (side: number, pose: string) => {
    const sx = side * 92, sy = 250;
    const P: Record<string, number[][]> = {
      down: [[sx, sy], [side * 140, 380], [side * 95, 470]],
      up: [[sx, sy], [side * 200, 250], [side * 230, 110]],
      wave2: [[sx, sy], [side * 220, 230], [side * 290, 130]],
      chest: [[sx, sy], [side * 150, 400], [side * 40, 370]],
      chin: [[sx, sy], [side * 150, 330], [side * 60, 150]],
      hip: [[sx, sy], [side * 190, 350], [side * 120, 440]],
      point: [[sx, sy], [side * 220, 270], [side * 330, 250]],
      forward: [[sx, sy], [side * 170, 330], [side * 110, 320]],
      fwd1: [[sx, sy], [side * 170, 360], [side * 170, 440]],
      back1: [[sx, sy], [side * 110, 380], [side * 40, 460]],
    };
    const pts = P[pose] ?? P.down;
    const d = `M${pts[0][0]} ${pts[0][1]} Q${pts[1][0]} ${pts[1][1]} ${pts[2][0]} ${pts[2][1]}`;
    return (
      <g key={side}>
        <path d={d} stroke={INK} strokeWidth={66} fill="none" strokeLinecap="round" />
        <path d={d} stroke={shirt} strokeWidth={54} fill="none" strokeLinecap="round" />
        {body === 'coat' && <circle cx={pts[2][0] - side * 4} cy={pts[2][1] - 10} r={30} fill="#fff" {...st} />}
        <circle cx={pts[2][0]} cy={pts[2][1]} r={30} fill={SK} {...st} />
        {holding === 'phone' && side === 1 && (
          <g transform={`translate(${pts[2][0] - 10} ${pts[2][1] - 70}) rotate(-8)`}>
            <rect x={-30} y={-50} width={60} height={110} rx={12} fill="#2B2A35" {...st} />
            <rect x={-22} y={-40} width={44} height={84} rx={6} fill="#5FD0FF" />
          </g>
        )}
      </g>
    );
  };

  // ---------------- torso / legs
  const legs = body === 'dress' ? null : (
    <g>
      <rect x={-78} y={460 - legL} width={64} height={270} rx={10} fill={body === 'coat' ? '#F2EDE2' : pants} {...st} />
      <rect x={14} y={460 - legR} width={64} height={270} rx={10} fill={body === 'coat' ? '#F2EDE2' : pants} {...st} />
      {body === 'coat' && (
        <>
          <rect x={-78} y={460 - legL} width={64} height={110} rx={10} fill={pants} {...st} />
          <rect x={14} y={460 - legR} width={64} height={110} rx={10} fill={pants} {...st} />
        </>
      )}
      <ellipse cx={-56} cy={738 - legL} rx={58} ry={28} fill={shoe} {...st} />
      <ellipse cx={56} cy={738 - legR} rx={58} ry={28} fill={shoe} {...st} />
      {body === 'coat' && [-56, 56].map((cx, i) => <rect key={i} x={cx - 14} y={722 - (i ? legR : legL)} width={28} height={14} rx={3} fill="#E8C46A" stroke={INK} strokeWidth={3} />)}
    </g>
  );
  const torso =
    body === 'hoodie' ? (
      <g>
        <path d="M-110 230 Q-100 180 0 176 Q100 180 110 230 Z" fill={shirtD} {...st} />
        <path d="M-118 250 Q-120 220 -80 214 L80 214 Q120 220 118 250 L130 470 Q0 492 -130 470 Z" fill={shirt} {...st} />
        <path d="M-70 380 L70 380 L84 450 L-84 450 Z" fill={shirtD} opacity={0.35} {...st} />
        <path d="M-40 214 Q0 252 40 214" fill="#fff" opacity={0.9} {...st} />
        <line x1={-22} y1={236} x2={-24} y2={300} stroke="#fff" strokeWidth={7} strokeLinecap="round" />
        <line x1={22} y1={236} x2={24} y2={300} stroke="#fff" strokeWidth={7} strokeLinecap="round" />
        <circle cx={-24} cy={304} r={6} fill="#fff" />
        <circle cx={24} cy={304} r={6} fill="#fff" />
      </g>
    ) : body === 'coat' ? (
      <g>
        <path d="M-122 250 Q-124 218 -82 212 L82 212 Q124 218 122 250 L150 590 Q0 610 -150 590 Z" fill={shirt} {...st} />
        <path d="M-40 214 L0 300 L40 214 L30 214 L0 270 L-30 214 Z" fill={shirtD} {...st} />
        <path d="M-60 214 L0 470 L60 214" fill="#E9D8B4" opacity={0.9} {...st} />
        <path d="M-34 212 Q0 250 34 212 L22 280 Q0 300 -22 280 Z" fill="#fff" {...st} />
        {[320, 380, 440].map((cy) => <circle key={cy} cx={26} cy={cy} r={8} fill="#E8C46A" stroke={INK} strokeWidth={3} />)}
        <path d="M-150 590 L-80 470 M150 590 L80 470" stroke={shirtD} strokeWidth={8} />
      </g>
    ) : (
      <g>
        <path d="M-210 740 Q-170 420 -90 400 L90 400 Q170 420 210 740 Z" fill={shirt} {...st} />
        <path d="M-100 250 Q-104 216 -70 212 L70 212 Q104 216 100 250 L96 420 L-96 420 Z" fill={shirtD} {...st} />
        <path d="M-60 212 Q0 270 60 212" fill="#fff" {...st} />
        <path d="M-150 620 Q0 660 150 620" stroke={shirtD} strokeWidth={8} fill="none" />
      </g>
    );

  return (
    <g opacity={opacity} transform={`translate(${x} ${y + bobY * scale * K}) scale(${scale * K * facing} ${scale * K})`}>
      <ellipse cx={0} cy={8} rx={190} ry={26} fill="#000" opacity={0.12} />
      <g transform="translate(0 -760)">
        {legs}
        <g transform="translate(0 40)">{hairBack}</g>
        {torso}
        {arm(-1, aL)}
        {arm(1, aR)}
        <g transform="translate(0 40)">
          <ellipse cx={-150} cy={10} rx={26} ry={36} fill={SK} {...st} />
          <ellipse cx={150} cy={10} rx={26} ry={36} fill={SK} {...st} />
          <circle cx={0} cy={0} r={152} fill={SK} {...st} />
          {p.old && <path d="M-110 30 q10 8 20 0 M90 30 q10 8 20 0" stroke={SK2} strokeWidth={5} fill="none" />}
          {hairFront}
          <g transform={facing === -1 ? 'scale(-1 1)' : undefined}>{face}</g>
          {tricorn && (
            <g transform="translate(0 -130)">
              <path d="M-230 30 Q-120 -40 0 -130 Q120 -40 230 30 Q120 0 0 14 Q-120 0 -230 30 Z" fill={tricorn} {...st} />
              <path d="M-200 18 Q-100 -26 0 -104 Q100 -26 200 18" stroke="#E8C46A" strokeWidth={8} fill="none" />
            </g>
          )}
          {crown && (
            <g transform="translate(0 -190)">
              <path d="M-100 60 L-110 -40 L-50 10 L0 -70 L50 10 L110 -40 L100 60 Z" fill="#F5B82E" {...st} />
              <circle cx={0} cy={20} r={14} fill="#E2453A" />
            </g>
          )}
        </g>
      </g>
    </g>
  );
};

// Channel heroes
export const ROMA = { body: 'hoodie' as const, hair: 'spiky', hairTint: '#7A4A22', shirt: '#22B573', shirtD: '#178A56', pants: '#26315C', shoe: '#FFFFFF' };
export const TIM = { body: 'hoodie' as const, hair: 'flat', hairTint: '#1E1A2E', shirt: '#8B5CF6', shirtD: '#6B3FE0', pants: '#2B2A35', shoe: '#24222E' };
export const Roma: React.FC<QProps> = (p) => <QPerson {...ROMA} phase={1} {...p} wig={undefined} tricorn={undefined} />;
export const Tim: React.FC<QProps> = (p) => <QPerson {...TIM} phase={2} {...p} wig={undefined} tricorn={undefined} />;
