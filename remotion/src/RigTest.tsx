// Trọng 14/12: thử 60 giây "bước nhảy" hình ảnh cho video dài, khuôn RIÊNG, không đụng Story.tsx (video đang chạy không đổi).
// 3 thứ mới so với lượt 9:
// 1. Con rối 2D: nhân vật vẫn là ảnh Pudgy phẳng nhưng ĐẦU nghiêng quanh cổ bằng biến dạng mềm (SVG feDisplacementMap,
//    ảnh dịch chuyển do rig_detect.py tạo), thân đứng yên, nên không còn kiểu "tờ giấy lắc". Mắt chớp bằng mí phủ đúng màu da.
//    Linh vật dẫn chuyện mở mỏ theo giọng (đổi ảnh mỏ khép / mỏ mở theo âm lượng từng khung).
// 2. Đồ hoạ động cho số liệu: bộ đếm số, dòng thời gian, thẻ lật, mũi tên vẽ dần, ghim địa điểm, đường bay, dấu mộc.
// 3. Máy quay đẩy chậm có lớp gần xa (phông chạy chậm hơn nhân vật), chỉnh màu theo lời kể.
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {FONT, clamp, useFonts} from './ui';

const INK = '#1C1A2E';
const PAPER = '#FBF8F1';
const GOLD = '#FFC93C';
const GREEN = '#2E9D5B';
const RED = '#E2504C';

type Eye = {x: number; y: number; w: number; h: number; lid: string};
type Rig = {eyes?: Eye[]; map?: string; M?: number; pad?: number; iw: number; ih: number};
type Char = {src: string; x: number; y: number; h: number; t?: number; out?: number; anim?: 'up' | 'left' | 'right' | 'pop' | 'none';
  flip?: boolean; rig?: Rig; talk?: string; seed?: number; z?: number; tilt?: number};
type Prop = {src: string; x: number; y: number; h: number; t?: number; out?: number; anim?: 'up' | 'pop' | 'drop' | 'none'; label?: string; float?: boolean};
type Mg = {type: string; t: number; out?: number; [k: string]: any};
type Grade = {t: number; sat: number; bright: number};
type Shot = {start: number; dur: number; kind: 'scene' | 'board' | 'video'; set?: string; bg?: string; video?: string;
  push?: {x: number; y: number; z: number}; grade?: Grade[]; flash?: number[]; chars?: Char[]; props?: Prop[]; mg?: Mg[]};
type SubCue = {start: number; end: number; text: string};
export type RigTestProps = {fps: number; width: number; height: number; duration: number; audio?: string; amp?: number[];
  shots: Shot[]; subtitles?: SubCue[]};

const useT = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return {f, fps, t: f / fps};
};
const easeOut = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const sp = (f: number, fps: number, t0: number, cfg = {damping: 13, stiffness: 150, mass: 0.8}) =>
  spring({frame: f - Math.round(t0 * fps), fps, config: cfg});
const fadeOut = (f: number, fps: number, out?: number) => (out == null ? 1 : interpolate(f, [out * fps - 6, out * fps], [1, 0], clamp));

// ---------- con rối ----------
// mắt chớp: mỗi nhân vật một nhịp riêng (2,6 đến 4,8 giây), thỉnh thoảng chớp đôi
const blinkK = (t: number, seed: number) => {
  let acc = 0.6 + (seed % 1.3);
  let i = 0;
  while (acc < t + 1) {
    const d = t - acc;
    if (d >= 0 && d < 0.2) return d < 0.07 ? d / 0.07 : d < 0.1 ? 1 : 1 - (d - 0.1) / 0.1;
    const r = Math.abs(Math.sin(seed * 12.9898 + i * 78.233) * 43758.5453) % 1;
    acc += r < 0.18 ? 0.32 : 2.6 + r * 2.2;
    i++;
  }
  return 0;
};

const Puppet: React.FC<{c: Char; W: number; H: number; amp: number[]; id: string}> = ({c, W, H, amp, id}) => {
  const {f, fps, t} = useT();
  const t0 = c.t ?? 0;
  if (f < Math.round(t0 * fps)) return null;
  const k = sp(f, fps, t0, {damping: 15, stiffness: 120, mass: 0.9});
  const o = Math.min(1, k * 1.8) * fadeOut(f, fps, c.out);
  const rig = c.rig;
  const h = c.h * H;
  const w = rig ? (h * rig.iw) / rig.ih : h;
  const seed = c.seed ?? (c.x * 7.3 + c.y * 3.1);
  const g = t - t0;
  const a = amp[f] ?? 0;
  const talking = !!c.talk;
  // nghiêng đầu: dao động chậm, lệch pha theo nhân vật; giữ mượt, không giật theo từng âm tiết
  let deg = (c.tilt ?? 1.6) * Math.sin(g * 1.15 + seed) + 0.5 * Math.sin(g * 0.5 + seed * 2.1);
  if (talking) deg += 0.5 * Math.sin(g * 1.6 + seed);
  const scale = rig?.map && rig.M ? 2 * rig.M * (h / rig.ih) * (deg * Math.PI) / 180 : 0;
  const bob = Math.sin(g * 1.3 + seed) * 1.0;   // nhích thở cực nhẹ và mượt, bỏ nhảy tưng tưng theo âm lượng
  const an = c.anim ?? 'up';
  let tx = 0, ty = 0, sc = 1;
  if (an === 'up') ty = (1 - k) * H * 0.35;
  if (an === 'left') tx = (1 - k) * -W * 0.5;
  if (an === 'right') tx = (1 - k) * W * 0.5;
  if (an === 'pop') sc = 0.85 + 0.15 * k;
  const bk = blinkK(g, seed);
  // mỏ: mở khi giọng to hơn ngưỡng (xét cả khung trước và sau để khỏi nhấp nháy)
  const open = talking && Math.max(amp[f] ?? 0, amp[f - 1] ?? 0, amp[f + 1] ?? 0) > 0.3 && ((f >> 1) % 3 !== 2 || a > 0.6);
  const src = open && c.talk ? c.talk : c.src;
  return (
    <div style={{position: 'absolute', left: c.x * W - w / 2, top: c.y * H - h, width: w, height: h, zIndex: c.z ?? 2, opacity: o,
      transform: `translate(${tx}px, ${ty + bob}px) scale(${sc})${c.flip ? ' scaleX(-1)' : ''}`, transformOrigin: '50% 100%',
      filter: 'drop-shadow(0 16px 20px rgba(10, 14, 30, 0.35))'}}>
      <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{overflow: 'visible'}}>
        <defs>
          {rig?.map ? (
            <filter id={`w${id}`} x={-w * 0.1} y={-h * 0.1} width={w * 1.2} height={h * 1.2} filterUnits="userSpaceOnUse"
              primitiveUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
              <feImage href={staticFile(rig.map)} x={-w * (rig.pad ?? 0)} y={-h * (rig.pad ?? 0)} width={w * (1 + 2 * (rig.pad ?? 0))}
                height={h * (1 + 2 * (rig.pad ?? 0))} preserveAspectRatio="none" result="m" />
              <feDisplacementMap in="SourceGraphic" in2="m" scale={scale} xChannelSelector="R" yChannelSelector="G" />
            </filter>
          ) : null}
          {(rig?.eyes ?? []).map((e, i) => (
            <clipPath key={i} id={`e${id}_${i}`}>
              <ellipse cx={e.x * w} cy={e.y * h} rx={e.w * w * 0.68} ry={e.h * h * 0.66} />
            </clipPath>
          ))}
        </defs>
        <g filter={rig?.map ? `url(#w${id})` : undefined}>
          <image href={staticFile(src)} x={0} y={0} width={w} height={h} />
          {bk > 0 ? (rig?.eyes ?? []).map((e, i) => {
            const ew = e.w * w * 1.36, eh = e.h * h * 1.32;
            const x0 = e.x * w - ew / 2, y0 = e.y * h - eh / 2;
            const ly = y0 + eh * bk;
            return (
              <g key={i} clipPath={`url(#e${id}_${i})`}>
                <rect x={x0} y={y0 - 2} width={ew} height={eh * bk + 2} fill={e.lid} />
                {bk > 0.45 ? <path d={`M ${x0} ${ly - eh * 0.06} Q ${x0 + ew / 2} ${ly + eh * 0.1} ${x0 + ew} ${ly - eh * 0.06}`}
                  stroke={INK} strokeWidth={Math.max(2.5, eh * 0.13)} fill="none" strokeLinecap="round" /> : null}
              </g>
            );
          }) : null}
        </g>
      </svg>
    </div>
  );
};

const PropView: React.FC<{p: Prop; W: number; H: number}> = ({p, W, H}) => {
  const {f, fps, t} = useT();
  const t0 = p.t ?? 0;
  if (f < Math.round(t0 * fps)) return null;
  const k = sp(f, fps, t0, {damping: 12, stiffness: 170, mass: 0.7});
  const o = Math.min(1, k * 1.8) * fadeOut(f, fps, p.out);
  const h = p.h * H;
  let ty = 0, sc = 1;
  if ((p.anim ?? 'pop') === 'pop') sc = 0.6 + 0.4 * k;
  if (p.anim === 'up') ty = (1 - k) * H * 0.3;
  if (p.anim === 'drop') ty = (1 - k) * -H * 0.5;
  const fl = p.float === false ? 0 : Math.sin((t - t0) * 1.8 + p.x * 9) * 6;
  return (
    <div style={{position: 'absolute', left: p.x * W, top: p.y * H, zIndex: 3, opacity: o, textAlign: 'center',
      transform: `translate(-50%, -50%) translateY(${ty + fl}px) scale(${sc})`}}>
      <Img src={staticFile(p.src)} style={{height: h, filter: 'drop-shadow(0 14px 18px rgba(10, 14, 30, 0.35))'}} />
      {p.label ? <div style={{marginTop: 6}}><Pill text={p.label} color={INK} size={34} /></div> : null}
    </div>
  );
};

// ---------- đồ hoạ động ----------
const Pill: React.FC<{text: string; color?: string; size?: number; light?: boolean}> = ({text, color = INK, size = 44, light}) => (
  <span style={{display: 'inline-block', fontFamily: FONT, fontWeight: 900, fontSize: size, lineHeight: 1.1, letterSpacing: '-0.01em',
    color: light ? INK : '#FFFFFF', background: light ? '#FFFFFF' : color, padding: `${size * 0.22}px ${size * 0.5}px`, borderRadius: size * 0.4,
    border: light ? `${Math.max(3, size * 0.08)}px solid ${color}` : 'none', boxShadow: '0 10px 24px rgba(10, 14, 30, 0.28)', whiteSpace: 'nowrap'}}>{text}</span>
);

const vnNum = (v: number, dec: number) => {
  const s = v.toFixed(dec);
  const [i, d] = s.split('.');
  const ii = i.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  return d ? `${ii},${d}` : ii;
};

const MgView: React.FC<{m: Mg; W: number; H: number}> = ({m, W, H}) => {
  const {f, fps, t} = useT();
  if (f < Math.round(m.t * fps)) return null;
  const k = sp(f, fps, m.t);
  const o = Math.min(1, k * 1.6) * fadeOut(f, fps, m.out);
  const g = t - m.t;
  const at = (x: number, y: number, extra: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', left: x * W, top: y * H,
    transform: 'translate(-50%, -50%)', opacity: o, zIndex: 20, ...extra});

  if (m.type === 'chip') {
    return <div style={at(m.x, m.y, {transform: `translate(-50%, -50%) translateY(${(1 - k) * -30}px) scale(${0.7 + 0.3 * Math.min(1, k)})`})}>
      <Pill text={m.text} color={m.color ?? INK} size={m.size ?? 46} light={m.light} /></div>;
  }
  if (m.type === 'counter' || m.type === 'bignum') {
    const p = easeOut(g / (m.dur ?? 1.2));
    const v = (m.from ?? 0) + ((m.to ?? 0) - (m.from ?? 0)) * p;
    const done = p >= 0.999;
    const pulse = done ? 1 + 0.05 * Math.max(0, 1 - (g - (m.dur ?? 1.2)) * 3) : 1;
    return (
      <div style={at(m.x, m.y, {textAlign: 'center', transform: `translate(-50%, -50%) scale(${(0.8 + 0.2 * Math.min(1, k)) * pulse})`})}>
        {m.kicker ? <div style={{marginBottom: 8}}><Pill text={m.kicker} color={m.color ?? GREEN} size={34} /></div> : null}
        <div style={{fontFamily: FONT, fontWeight: 900, fontSize: m.size ?? 190, lineHeight: 1, color: m.color ?? GREEN, letterSpacing: '-0.03em',
          textShadow: '0 6px 0 rgba(28, 26, 46, 0.18)', WebkitTextStroke: m.stroke ? `6px ${INK}` : undefined,
          background: m.panel ? '#FFFFFF' : undefined, padding: m.panel ? '10px 34px' : undefined, borderRadius: 28,
          boxShadow: m.panel ? '0 18px 40px rgba(10,14,30,0.25)' : undefined}}>
          {m.prefix ?? ''}{vnNum(v, m.dec ?? 0)}{m.suffix ?? ''}
        </div>
        {m.label ? <div style={{fontFamily: FONT, fontWeight: 800, fontSize: m.labelSize ?? 40, color: m.labelColor ?? INK, marginTop: 10,
          background: m.panel ? 'rgba(255,255,255,0.92)' : undefined, padding: m.panel ? '4px 16px' : undefined, borderRadius: 12,
          opacity: interpolate(g, [0.3, 0.7], [0, 1], clamp)}}>{m.label}</div> : null}
      </div>
    );
  }
  if (m.type === 'timeline') {
    const x0 = m.x0 * W, x1 = m.x1 * W, y = m.y * H;
    const p = easeOut(g / (m.dur ?? 1.2));
    const years: (number | string)[] = m.years;
    // 28/12: mốc chữ (vd "Mua tiệm", "Năm 2: hoàn vốn") trước đây tính (chữ - chữ) = NaN nên mốc dồn sai chỗ; mốc không phải số thì chia đều
    const nums = years.map((v, i) => (Number.isFinite(Number(v)) ? Number(v) : NaN));
    const allNum = nums.every((v) => Number.isFinite(v));
    const pos = years.map((_, i) => (allNum ? nums[i] : i));
    const y0 = pos[0], yN = pos[pos.length - 1];
    return (
      <div style={{position: 'absolute', inset: 0, opacity: o, zIndex: 18}}>
        <div style={{position: 'absolute', left: x0, top: y - 6, width: (x1 - x0) * p, height: 12, borderRadius: 6, background: INK}} />
        {years.map((yy, i) => {
          const fx = (pos[i] - y0) / ((yN - y0) || 1);
          const on = p >= fx - 0.001;
          // 28/12 (khung thật video Âm thầm mua 6 thứ): mốc cuối có fx = 1 nên (p - fx) luôn = 0, mốc cuối chỉ to 20%.
          // Tính theo thời gian chạy tiếp sau khi đường kẻ xong, mốc nào cũng phóng đủ cỡ.
          const lin = g / (m.dur ?? 1.2);
          const kk = on ? Math.min(1, 0.2 + Math.max(0, lin - fx) * 6) : 0;
          const end = i === 0 || i === years.length - 1;
          return (
            <div key={i} style={{position: 'absolute', left: x0 + (x1 - x0) * fx, top: y, transform: `translate(-50%, -50%) scale(${kk})`, textAlign: 'center'}}>
              <div style={{width: end ? 40 : 24, height: end ? 40 : 24, borderRadius: 999, background: end ? GOLD : '#FFFFFF', border: `6px solid ${INK}`, margin: '0 auto'}} />
              <div style={{position: 'absolute', top: end ? 50 : 40, left: '50%', transform: 'translateX(-50%)', fontFamily: FONT, fontWeight: end ? 900 : 700,
                fontSize: end ? 50 : 34, color: INK, whiteSpace: 'nowrap'}}>{yy}</div>
            </div>
          );
        })}
      </div>
    );
  }
  if (m.type === 'cards') {
    const n: number = m.n ?? 3;
    const gap = m.gap ?? 0.16;
    return (
      <div style={{position: 'absolute', inset: 0, zIndex: 18, opacity: fadeOut(f, fps, m.out)}}>
        {Array.from({length: n}).map((_, i) => {
          const kk = sp(f, fps, m.t + i * 0.18, {damping: 12, stiffness: 140, mass: 0.8});
          if (f < Math.round((m.t + i * 0.18) * fps)) return null;
          const x = (m.x + (i - (n - 1) / 2) * gap) * W;
          const rot = (i - (n - 1) / 2) * 5 * (1 - 0.3 * kk) + Math.sin(g * 2 + i) * 1.5;
          return (
            <div key={i} style={{position: 'absolute', left: x, top: m.y * H, width: 230, height: 310, marginLeft: -115, marginTop: -155,
              transform: `translateY(${(1 - kk) * H * 0.6}px) rotate(${rot}deg)`, borderRadius: 26, background: INK,
              border: `8px solid ${GOLD}`, boxShadow: '0 22px 40px rgba(10,14,30,0.35)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <div style={{position: 'absolute', top: -34, left: -34, width: 76, height: 76, borderRadius: 999, background: GOLD, border: `6px solid ${INK}`,
                fontFamily: FONT, fontWeight: 900, fontSize: 46, color: INK, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{i + 1}</div>
              <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 150, color: GOLD, opacity: 0.9}}>?</div>
            </div>
          );
        })}
        {m.label ? <div style={{position: 'absolute', left: m.x * W, top: (m.y + 0.23) * H, transform: 'translateX(-50%)',
          opacity: interpolate(g, [0.5, 0.9], [0, 1], clamp)}}><Pill text={m.label} color={GREEN} size={44} /></div> : null}
      </div>
    );
  }
  if (m.type === 'arrow') {
    const p = easeOut(g / (m.dur ?? 0.8));
    const [ax, ay] = [m.a[0] * W, m.a[1] * H];
    const [bx, by] = [m.b[0] * W, m.b[1] * H];
    const cx = (ax + bx) / 2, cy = Math.min(ay, by) - (m.bend ?? 0.12) * H;
    const len = 1400;
    return (
      <svg style={{position: 'absolute', inset: 0, zIndex: 17, opacity: fadeOut(f, fps, m.out)}} width={W} height={H}>
        <path d={`M ${ax} ${ay} Q ${cx} ${cy} ${bx} ${by}`} fill="none" stroke={m.color ?? INK} strokeWidth={14} strokeLinecap="round"
          strokeDasharray={m.dashed ? '4 30' : `${len}`} strokeDashoffset={m.dashed ? 0 : len * (1 - p)}
          style={m.dashed ? {clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`} : undefined} />
        {p > 0.95 && !m.noHead ? <circle cx={bx} cy={by} r={18} fill={m.color ?? INK} /> : null}
        {m.dot ? (() => {
          // chấm đi theo đường cong (máy bay nhỏ)
          const q = p;
          const x = (1 - q) * (1 - q) * ax + 2 * (1 - q) * q * cx + q * q * bx;
          const y = (1 - q) * (1 - q) * ay + 2 * (1 - q) * q * cy + q * q * by;
          return <g transform={`translate(${x} ${y})`}><circle r={26} fill={GOLD} stroke={INK} strokeWidth={7} /></g>;
        })() : null}
      </svg>
    );
  }
  if (m.type === 'pin') {
    const kk = sp(f, fps, m.t, {damping: 9, stiffness: 160, mass: 0.8});
    return (
      <div style={at(m.x, m.y, {transform: `translate(-50%, -100%) translateY(${(1 - kk) * -H * 0.4}px)`, textAlign: 'center'})}>
        <div style={{display: 'inline-block', background: '#FFFFFF', borderRadius: 22, padding: '14px 28px', boxShadow: '0 16px 34px rgba(10,14,30,0.3)',
          border: `5px solid ${INK}`}}>
          <div style={{fontFamily: FONT, fontWeight: 900, fontSize: m.size ?? 58, color: m.color ?? RED, lineHeight: 1.05}}>{m.title}</div>
          {m.sub ? <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 32, color: INK, marginTop: 4}}>{m.sub}</div> : null}
        </div>
        <svg width={70} height={90} viewBox="0 0 70 90" style={{display: 'block', margin: '-4px auto 0'}}>
          <path d="M35 88 C 20 60, 4 46, 4 32 A 31 31 0 1 1 66 32 C 66 46, 50 60, 35 88 Z" fill={m.color ?? RED} stroke={INK} strokeWidth={6} />
          <circle cx={35} cy={32} r={11} fill="#FFFFFF" />
        </svg>
      </div>
    );
  }
  if (m.type === 'lower') {
    const kk = sp(f, fps, m.t, {damping: 16, stiffness: 140, mass: 0.9});
    const k2 = sp(f, fps, m.t + 0.15, {damping: 16, stiffness: 140, mass: 0.9});
    return (
      <div style={{position: 'absolute', left: 90, bottom: 110, zIndex: 25, opacity: fadeOut(f, fps, m.out)}}>
        <div style={{transform: `translateX(${(1 - kk) * -900}px)`, display: 'flex', alignItems: 'stretch'}}>
          <div style={{width: 18, background: GOLD, borderRadius: '10px 0 0 10px'}} />
          <div style={{background: INK, padding: '14px 34px 12px 26px', borderRadius: '0 14px 14px 0'}}>
            <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 64, color: '#FFFFFF', letterSpacing: '0.01em', lineHeight: 1}}>{m.name}</div>
          </div>
        </div>
        <div style={{transform: `translateX(${(1 - k2) * -900}px)`, marginTop: 8, marginLeft: 18, display: 'inline-block', background: '#FFFFFF',
          padding: '6px 20px', borderRadius: 10, fontFamily: FONT, fontWeight: 800, fontSize: 34, color: INK, boxShadow: '0 8px 18px rgba(10,14,30,0.25)'}}>{m.role}</div>
      </div>
    );
  }
  if (m.type === 'chapter') {
    const k2 = sp(f, fps, m.t + 0.25);
    const u = easeOut((g - 0.5) / 0.6);
    return (
      <div style={{position: 'absolute', inset: 0, zIndex: 20, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', opacity: o}}>
        <div style={{transform: `scale(${0.6 + 0.4 * Math.min(1, k)})`}}><Pill text={m.kicker} color={GREEN} size={46} /></div>
        <div style={{marginTop: 34, fontFamily: FONT, fontWeight: 900, fontSize: 104, color: INK, letterSpacing: '-0.02em', textAlign: 'center',
          transform: `translateY(${(1 - Math.min(1, k2)) * 60}px)`, opacity: Math.min(1, k2 * 1.5), position: 'relative'}}>
          {m.title}
          <div style={{position: 'absolute', left: 0, bottom: -10, height: 12, width: `${u * 100}%`, background: GOLD, borderRadius: 6}} />
        </div>
        <div style={{display: 'flex', gap: 22, marginTop: 60}}>
          {Array.from({length: m.total ?? 5}).map((_, i) => {
            const kk = sp(f, fps, m.t + 0.6 + i * 0.08);
            const cur = i + 1 === (m.part ?? 1);
            return <div key={i} style={{width: cur ? 70 : 26, height: 26, borderRadius: 13, background: cur ? GREEN : '#D8D1BF',
              transform: `scale(${Math.min(1, kk)})`}} />;
          })}
        </div>
      </div>
    );
  }
  if (m.type === 'stamp') {
    const kk = sp(f, fps, m.t, {damping: 10, stiffness: 260, mass: 0.6});
    return (
      <div style={at(m.x, m.y, {transform: `translate(-50%, -50%) rotate(${m.rot ?? -9}deg) scale(${2.4 - 1.4 * Math.min(1, kk)})`,
        opacity: Math.min(1, kk * 2) * fadeOut(f, fps, m.out)})}>
        <div style={{fontFamily: FONT, fontWeight: 900, fontSize: m.size ?? 130, color: m.color ?? RED, border: `12px solid ${m.color ?? RED}`,
          borderRadius: 24, padding: '4px 40px', letterSpacing: '0.04em', background: 'rgba(255,255,255,0.88)', whiteSpace: 'nowrap'}}>{m.text}</div>
      </div>
    );
  }
  if (m.type === 'logo') {
    return <div style={at(m.x, m.y, {transform: `translate(-50%, -50%) scale(${0.6 + 0.4 * Math.min(1, k)})`})}>
      <div style={{background: '#FFFFFF', borderRadius: 30, padding: 22, boxShadow: '0 16px 34px rgba(10,14,30,0.25)'}}>
        <Img src={staticFile(m.src)} style={{height: m.h * H, display: 'block'}} /></div></div>;
  }
  return null;
};

// ---------- cảnh ----------
const Paper: React.FC<{W: number; H: number; bg?: string}> = ({W, H, bg}) => {
  const {t} = useT();
  return (
    <AbsoluteFill style={{background: PAPER}}>
      {bg ? (<>
        <Img src={staticFile(bg)} style={{position: 'absolute', inset: -60, width: W + 120, height: H + 120, objectFit: 'cover',
          filter: 'blur(16px) saturate(1.1)', transform: `scale(${1.05 + t * 0.004})`}} />
        <AbsoluteFill style={{background: 'rgba(251, 248, 241, 0.7)'}} />
      </>) : null}
      <AbsoluteFill style={{backgroundImage: 'radial-gradient(#E1D9C4 2.6px, transparent 2.8px)', backgroundSize: '46px 46px',
        backgroundPosition: `${t * 6}px ${t * 3}px`, opacity: 0.75}} />
    </AbsoluteFill>
  );
};

const ShotView: React.FC<{s: Shot; W: number; H: number; amp: number[]; idx: number}> = ({s, W, H, amp, idx}) => {
  const {f, fps} = useT();
  const p = Math.min(1, f / Math.max(1, s.dur * fps));
  const pe = p * p * (3 - 2 * p);
  const push = s.push ?? {x: 0.5, y: 0.5, z: 0.06};
  // máy quay đẩy: phông chạy ít, lớp nhân vật chạy nhiều hơn (lệch lớp gần xa)
  const bgS = 1.02 + push.z * 0.6 * pe;
  const fgS = 1 + push.z * pe;
  let sat = 1, bright = 1;
  if (s.grade?.length) {
    const ts = s.grade.map((g) => (g.t - s.start) * fps);
    sat = interpolate(f, ts.length > 1 ? ts : [ts[0], ts[0] + 1], s.grade.length > 1 ? s.grade.map((g) => g.sat) : [s.grade[0].sat, s.grade[0].sat], clamp);
    bright = interpolate(f, ts.length > 1 ? ts : [ts[0], ts[0] + 1], s.grade.length > 1 ? s.grade.map((g) => g.bright) : [s.grade[0].bright, s.grade[0].bright], clamp);
  }
  const flash = (s.flash ?? []).reduce((acc, ft) => Math.max(acc, interpolate(f, [(ft - s.start) * fps, (ft - s.start) * fps + 2, (ft - s.start) * fps + 9], [0, 0.85, 0], clamp)), 0);
  const origin = `${push.x * 100}% ${push.y * 100}%`;
  // vào cảnh: mờ dần 8 khung + phóng nhẹ
  const enter = idx > 0 ? interpolate(f, [0, 8], [0, 1], clamp) : 1;
  const mgOff = (m: Mg) => ({...m, t: m.t - s.start, out: m.out != null ? m.out - s.start : undefined});
  return (
    <AbsoluteFill style={{opacity: enter, transform: `scale(${1.03 - 0.03 * enter})`}}>
      {s.kind === 'video' && s.video ? (
        <OffthreadVideo src={staticFile(s.video)} volume={0} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      ) : (<>
        {s.kind === 'scene' && s.set ? (
          <AbsoluteFill style={{transform: `scale(${bgS})`, transformOrigin: origin, filter: `saturate(${sat}) brightness(${bright})`}}>
            <Img src={staticFile(s.set)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </AbsoluteFill>
        ) : <Paper W={W} H={H} bg={s.bg} />}
        <AbsoluteFill style={{transform: `scale(${fgS})`, transformOrigin: origin, filter: s.kind === 'scene' ? `saturate(${Math.max(0.4, sat)})` : undefined}}>
          {(s.props ?? []).map((pp, i) => <PropView key={i} p={{...pp, t: (pp.t ?? s.start) - s.start, out: pp.out != null ? pp.out - s.start : undefined}} W={W} H={H} />)}
          {(s.chars ?? []).map((c, i) => <Puppet key={i} id={`${idx}_${i}`} c={{...c, t: (c.t ?? s.start) - s.start, out: c.out != null ? c.out - s.start : undefined}}
            W={W} H={H} amp={amp.slice(Math.round(s.start * fps))} />)}
        </AbsoluteFill>
        {(s.mg ?? []).map((m, i) => <MgView key={i} m={mgOff(m)} W={W} H={H} />)}
        {flash > 0 ? <AbsoluteFill style={{background: '#FFFFFF', opacity: flash, zIndex: 40}} /> : null}
      </>)}
    </AbsoluteFill>
  );
};

export const RigTest: React.FC<RigTestProps> = (p) => {
  useFonts();
  const {width: W, height: H} = useVideoConfig();
  const f = useCurrentFrame();
  const t = f / p.fps;
  const amp = p.amp ?? [];
  const sub = p.subtitles?.find((c) => t >= c.start && t < c.end);
  return (
    <AbsoluteFill style={{background: PAPER}}>
      {p.shots.map((s, i) => (
        <Sequence key={i} from={Math.round(s.start * p.fps)} durationInFrames={Math.max(1, Math.round(s.dur * p.fps))}>
          <ShotView s={s} W={W} H={H} amp={amp} idx={i} />
        </Sequence>
      ))}
      {sub ? (
        <div style={{position: 'absolute', left: 80, right: 80, bottom: 44, textAlign: 'center', pointerEvents: 'none'}}>
          <span style={{fontFamily: FONT, fontWeight: 800, fontSize: 48, lineHeight: 1.2, color: '#FFFFFF',
            WebkitTextStroke: '10px #000000', paintOrder: 'stroke fill',
            textShadow: '0 3px 6px rgba(0,0,0,0.85)'}}>{sub.text}</span>
        </div>
      ) : null}
      {p.audio ? <Audio src={staticFile(p.audio)} /> : null}
    </AbsoluteFill>
  );
};
