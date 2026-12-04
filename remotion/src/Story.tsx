import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, clamp, FONT, useFonts} from './ui';

// Trọng 03/12: khuôn "kể chuyện kiểu Lóng". Lời đọc ở ngoài khung (không bong bóng, không phụ đề),
// câu nào cũng có hình riêng, và từng món trong hình bật ra ĐÚNG lúc giọng đọc tới chữ đó (mốc chữ đo bằng Whisper).
// Mọi hình ghép từ 1 bộ đồ nghề cố định (assets/kit): phông trống, nhân vật penguin, đạo cụ nền trong suốt.
// 3 kiểu cú hình:
//   scene: phông + nhân vật + đạo cụ + nhãn chữ ngắn, máy quay đẩy chậm
//   board: bảng trắng kiểu infographic, tiêu đề rồi từng ô (icon, số to, chú thích) hiện dần, dòng nguồn
//   split: chia trên dưới, 2 cảnh nhỏ đối lập (vd FOMO bán tháo / cụ Buffett đọc báo)
// Cộng thêm cameo: Smart Penguin thò vào góc phản ứng vài giây.

type Anim = 'pop' | 'left' | 'right' | 'up' | 'drop' | 'none';
type Idle = 'breathe' | 'bounce' | 'shake' | 'float' | 'none';
export type Thing = {src: string; x: number; y: number; h: number; t?: number; out?: number; flip?: boolean;
  anim?: Anim; idle?: Idle; rot?: number; z?: number};
export type Label = {text: string; x: number; y: number; t?: number; color?: string; size?: number; rot?: number};
export type SceneSpec = {set?: string; tint?: string; things?: Thing[]; labels?: Label[]; zoom?: 'in' | 'out' | 'none'; focus?: [number, number]};
export type Item = {t: number; icon?: string; big?: string; text?: string; count?: boolean; color?: string};
export type Shot = {start: number; dur: number; kind: 'scene' | 'board' | 'split'} & SceneSpec & {
  title?: string; items?: Item[]; layout?: 'single' | 'row' | 'list' | 'steps'; source?: string; accent?: string;
  top?: HalfSpec; bottom?: HalfSpec; titleT?: number;
};
export type Cameo = {t: number; dur: number; src: string; side: 'left' | 'right'; flip?: boolean};
export type StoryProps = {fps: number; width: number; height: number; duration: number; audio?: string; sfx?: string;
  shots: Shot[]; cameos?: Cameo[]; brand?: {name?: string}};

const INK = '#1C1A2E';
const PAPER = '#FBF8F1';
const GOLD = '#FFC93C';
const ACCENT = '#4F5BD5';   // màu nhấn mặc định của video cũ (tone() trong ui.tsx)
const SAFE_R = 130;      // mép phải bị nút của app che
const SAFE_B = 380;      // mép dưới bị tên kênh, mô tả che

const useT = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return {f, fps, t: f / fps};
};

// bật vào: lò xo nảy nhẹ; ra: mờ 5 khung
const appear = (f: number, fps: number, t0: number, out?: number) => {
  const k = spring({frame: f - Math.round(t0 * fps), fps, config: {damping: 11, stiffness: 170, mass: 0.7}});
  const o = out != null ? interpolate(f, [out * fps - 5, out * fps], [1, 0], clamp) : 1;
  return {k, o: Math.min(1, k * 1.6) * o, on: f >= Math.round(t0 * fps)};
};

const ThingView: React.FC<{th: Thing; W: number; H: number}> = ({th, W, H}) => {
  const {f, fps, t} = useT();
  const t0 = th.t ?? 0;
  const {k, o, on} = appear(f, fps, t0, th.out);
  if (!on) return null;
  const a = th.anim ?? 'pop';
  let tx = 0, ty = 0, sc = 1;
  if (a === 'pop') sc = 0.4 + 0.6 * k;
  if (a === 'left') tx = (1 - k) * -W * 0.7;
  if (a === 'right') tx = (1 - k) * W * 0.7;
  if (a === 'up') ty = (1 - k) * H * 0.4;
  if (a === 'drop') ty = (1 - k) * -H * 0.5;
  const g = t - t0;
  const idle = th.idle ?? 'breathe';
  let sy = 1, r = th.rot ?? 0, by = 0;
  if (idle === 'breathe') sy = 1 + 0.012 * Math.sin(g * 3.1);
  if (idle === 'bounce') by = -Math.abs(Math.sin(g * 7)) * 22;
  if (idle === 'shake') r += Math.sin(g * 40) * 2.2;
  if (idle === 'float') by = Math.sin(g * 2.4) * 14;
  const h = th.h * H;
  return (
    <div style={{position: 'absolute', left: th.x * W, top: th.y * H, height: h, zIndex: th.z ?? 1, opacity: o,
      transform: `translate(-50%, -100%) translate(${tx}px, ${ty + by}px) rotate(${r}deg) scale(${sc}) scaleY(${sy})`,
      transformOrigin: '50% 100%'}}>
      <Img src={staticFile(th.src)} style={{height: h, transform: th.flip ? 'scaleX(-1)' : undefined}} />
    </div>
  );
};

// Trọng 04/12: kênh Lóng chỉ mượn vibe HÌNH, còn CHỮ trên hình quay về kiểu thẻ trắng sạch của video Smart Penguin cũ
// (beats.tsx Card: nền trắng, viền nhấn trên, chữ Be Vietnam Pro đậm, bóng mềm). Không còn nhãn vàng viền đen kiểu truyện tranh.
const LabelView: React.FC<{lb: Label; W: number; H: number}> = ({lb, W, H}) => {
  const {f, fps} = useT();
  const {k, o, on} = appear(f, fps, lb.t ?? 0);
  if (!on) return null;
  const ac = lb.color ?? ACCENT;
  return (
    <div style={{position: 'absolute', left: lb.x * W, top: lb.y * H, zIndex: 5, opacity: o,
      transform: `translate(-50%, -50%) translateY(${(1 - k) * 24}px) scale(${0.9 + 0.1 * k})`,
      fontFamily: FONT, fontWeight: 800, fontSize: lb.size ?? 60, lineHeight: 1.1, color: C.ink, whiteSpace: 'pre',
      background: C.panel, padding: '18px 34px', borderRadius: 24, border: `1px solid ${C.line}`, borderTop: `6px solid ${ac}`,
      boxShadow: '0 20px 56px rgba(40,50,110,0.22)', textAlign: 'center', letterSpacing: -0.5}}>{lb.text}</div>
  );
};

// phông phủ kín khung; máy quay đẩy chậm vào (hoặc lùi ra) suốt cú hình
const SceneView: React.FC<{s: SceneSpec; W: number; H: number; dur: number}> = ({s, W, H, dur}) => {
  const {t} = useT();
  const p = Math.min(1, t / Math.max(0.5, dur));
  const z = s.zoom === 'none' ? 1 : s.zoom === 'out' ? 1.12 - 0.1 * p : 1.02 + 0.1 * p;
  const [fx, fy] = s.focus ?? [0.5, 0.6];
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: s.tint ?? '#DDE7FA'}}>
      <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: `${fx * 100}% ${fy * 100}%`}}>
        {s.set ? <Img src={staticFile(s.set)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
        {(s.things ?? []).map((th, i) => <ThingView key={i} th={th} W={W} H={H} />)}
      </AbsoluteFill>
      {(s.labels ?? []).map((lb, i) => <LabelView key={i} lb={lb} W={W} H={H} />)}
    </AbsoluteFill>
  );
};

// số đếm lên (5.502.284% đếm từ 0) trong 0,8 giây, giữ đúng dấu chấm ngăn nghìn kiểu Việt
const Counted: React.FC<{value: string; t0: number; count?: boolean}> = ({value, t0, count}) => {
  const {f, fps} = useT();
  const m = value.match(/^([^\d]*)([\d.,]+)(.*)$/);
  if (!count || !m) return <>{value}</>;
  const viet = /\d\.\d{3}/.test(m[2]);
  const target = parseFloat(viet ? m[2].replace(/\./g, '').replace(',', '.') : m[2].replace(/,/g, ''));
  const p = interpolate(f, [t0 * fps, t0 * fps + 0.8 * fps], [0, 1], {...clamp, easing: (x) => 1 - Math.pow(1 - x, 3)});
  const dec = viet ? (m[2].split(',')[1] || '').length : (m[2].split('.')[1] || '').length;
  const v = target * p;
  let s = dec ? v.toFixed(dec) : String(Math.round(v));
  if (viet) s = s.replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  else if (m[2].includes(',')) s = Math.round(v).toLocaleString('en-US');
  return <>{m[1] + s + m[3]}</>;
};

const ItemView: React.FC<{it: Item; size: 'xl' | 'md' | 'sm'; accent: string; dir: 'col' | 'row'}> = ({it, size, accent, dir}) => {
  const {f, fps} = useT();
  const {k, o, on} = appear(f, fps, it.t);
  if (!on) return null;
  const ic = size === 'xl' ? 300 : size === 'md' ? 210 : 150;
  const bs = size === 'xl' ? 150 : size === 'md' ? 100 : 80;
  const big = it.big ?? '';
  const fs = big.length > 10 ? bs * 0.62 : big.length > 7 ? bs * 0.8 : bs;
  return (
    <div style={{display: 'flex', flexDirection: dir === 'col' ? 'column' : 'row', alignItems: 'center', gap: dir === 'col' ? 14 : 34,
      opacity: o, transform: `translateY(${(1 - k) * 20}px)`, flex: dir === 'col' ? 1 : undefined}}>
      {it.icon ? <Img src={staticFile(it.icon)} style={{height: ic, width: ic, objectFit: 'contain'}} /> : null}
      <div style={{display: 'flex', flexDirection: 'column', alignItems: dir === 'col' ? 'center' : 'flex-start'}}>
        {big ? <div style={{fontFamily: FONT, fontWeight: 800, fontSize: fs, color: it.color ?? accent, lineHeight: 1,
          whiteSpace: 'nowrap', letterSpacing: -1}}>
          <Counted value={big} t0={it.t} count={it.count} /></div> : null}
        {it.text ? <div style={{fontFamily: FONT, fontWeight: big ? 700 : 800, fontSize: (size === 'xl' ? 50 : 40) * (big ? 1 : 1.3),
          color: big ? C.muted : C.ink, lineHeight: 1.2, marginTop: 12, textAlign: dir === 'col' ? 'center' : 'left',
          maxWidth: dir === 'col' ? 760 : 540, textWrap: 'balance'} as React.CSSProperties}>{it.text}</div> : null}
      </div>
    </div>
  );
};

// Bảng chữ kiểu video cũ: phông của bộ đồ nghề (nếu có) mờ phía sau giữ vibe, thẻ trắng nổi ở giữa
const Board: React.FC<{s: Shot; W: number; H: number}> = ({s, W, H}) => {
  const {f, fps} = useT();
  const items = s.items ?? [];
  const lay = s.layout ?? (items.length <= 1 ? 'single' : items.length === 2 ? 'row' : 'list');
  const accent = s.accent ?? ACCENT;
  const ck = spring({frame: f, fps, config: {damping: 16, stiffness: 150}});
  const tk = spring({frame: f - Math.round((s.titleT ?? 0) * fps), fps, config: {damping: 14, stiffness: 160}});
  const src = s.source ? interpolate(f, [fps * 0.6, fps * 0.9], [0, 1], clamp) : 0;
  const cardW = W - 60 - SAFE_R;
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      {s.set ? <Img src={staticFile(s.set)} style={{position: 'absolute', inset: -40, width: W + 80, height: H + 80, objectFit: 'cover',
        filter: 'blur(14px) saturate(0.85)', opacity: 0.55}} /> : null}
      <AbsoluteFill style={{background: s.set ? 'rgba(243,245,251,0.55)'
        : 'linear-gradient(150deg, #FFFFFF 0%, #F1F4FC 50%, #E7EDFB 100%)'}} />
      <div style={{position: 'absolute', top: 230, left: 60, width: cardW, bottom: SAFE_B - 40, display: 'flex', alignItems: 'center'}}>
        <div style={{width: '100%', borderRadius: 32, background: C.panel, border: `1px solid ${C.line}`, borderTop: `8px solid ${accent}`,
          boxShadow: '0 24px 64px rgba(40,50,110,0.18)', padding: '56px 52px 64px', boxSizing: 'border-box', position: 'relative',
          opacity: Math.min(1, ck * 1.4), transform: `translateY(${(1 - ck) * 60}px)`}}>
          {s.title ? (
            <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 64, lineHeight: 1.15, color: C.ink, letterSpacing: -0.5,
              textAlign: lay === 'list' || lay === 'steps' ? 'left' : 'center', marginBottom: 44, opacity: tk,
              textWrap: 'balance'} as React.CSSProperties}>{s.title}</div>
          ) : null}
          <div style={{display: 'flex', flexDirection: lay === 'row' ? 'row' : 'column',
            alignItems: lay === 'row' ? 'flex-start' : lay === 'single' ? 'center' : 'flex-start',
            justifyContent: 'center', gap: lay === 'list' || lay === 'steps' ? 36 : 30}}>
            {items.map((it, i) => (
              <React.Fragment key={i}>
                {lay === 'steps' && i > 0 && f >= Math.round(it.t * fps) ? (
                  <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 56, color: accent, marginLeft: 60, marginTop: -24, marginBottom: -24}}>↓</div>
                ) : null}
                <ItemView it={it} accent={accent} size={lay === 'single' ? 'xl' : lay === 'row' ? 'md' : 'sm'} dir={lay === 'row' || lay === 'single' ? 'col' : 'row'} />
              </React.Fragment>
            ))}
          </div>
          {s.source ? (
            <div style={{position: 'absolute', left: 52, right: 52, bottom: 20, fontFamily: FONT, fontWeight: 600, fontSize: 26,
              color: `${C.muted}AA`, opacity: src}}>Nguồn: {s.source}</div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

type HalfSpec = SceneSpec & {label?: string; labelColor?: string; labelT?: number};
const HalfLabel: React.FC<{s: HalfSpec; top: boolean}> = ({s, top}) => {
  const {f, fps} = useT();
  const {k, o, on} = appear(f, fps, s.labelT ?? 0.2);
  if (!on || !s.label) return null;
  return (
    <div style={{position: 'absolute', left: 50, top: top ? 190 : 40, fontFamily: FONT, fontWeight: 800, fontSize: 54, color: C.ink, opacity: o,
      transform: `scale(${0.9 + 0.1 * k})`, transformOrigin: '0% 50%',
      background: C.panel, padding: '12px 28px', borderRadius: 20, border: `1px solid ${C.line}`, borderLeft: `10px solid ${s.labelColor ?? ACCENT}`,
      boxShadow: '0 16px 44px rgba(40,50,110,0.22)'}}>{s.label}</div>
  );
};
const Half: React.FC<{s: HalfSpec; W: number; H: number; dur: number; top: boolean}> = ({s, W, H, dur, top}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: top ? 0 : H / 2, height: H / 2, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 0, top: -H / 4, width: W, height: H}}>
      <SceneView s={s} W={W} H={H} dur={dur} />
    </div>
    <HalfLabel s={s} top={top} />
  </div>
);

const Split: React.FC<{s: Shot; W: number; H: number}> = ({s, W, H}) => {
  const {f, fps} = useT();
  const k = spring({frame: f, fps, config: {damping: 16, stiffness: 150}});
  return (
    <AbsoluteFill style={{background: INK}}>
      <div style={{position: 'absolute', inset: 0, transform: `translateX(${(1 - k) * -W}px)`}}>
        {s.top ? <Half s={s.top} W={W} H={H} dur={s.dur} top /> : null}
      </div>
      <div style={{position: 'absolute', inset: 0, transform: `translateX(${(1 - k) * W}px)`}}>
        {s.bottom ? <Half s={s.bottom} W={W} H={H} dur={s.dur} top={false} /> : null}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: H / 2 - 7, height: 14, background: INK}} />
    </AbsoluteFill>
  );
};

// Smart Penguin thò vào từ góc dưới, nghiêng người, rồi rút ra
const CameoView: React.FC<{c: Cameo; W: number; H: number}> = ({c, W, H}) => {
  const {f, fps, t} = useT();
  const inK = spring({frame: f, fps, config: {damping: 12, stiffness: 150}});
  const outK = interpolate(f, [c.dur * fps - 8, c.dur * fps], [0, 1], clamp);
  const k = inK - outK;
  const size = 560;
  const left = c.side === 'left';
  return (
    <div style={{position: 'absolute', bottom: SAFE_B - 200, [left ? 'left' : 'right']: left ? -40 : SAFE_R - 70, height: size, zIndex: 20,
      transform: `translateY(${(1 - k) * (size + 260)}px) rotate(${(left ? 7 : -7) + Math.sin(t * 2.6) * 2}deg)`,
      transformOrigin: '50% 100%'}}>
      <Img src={staticFile(c.src)} style={{height: size, transform: c.flip ? 'scaleX(-1)' : undefined,
        filter: 'drop-shadow(0 10px 0 rgba(28,26,46,0.35))'}} />
    </div>
  );
};

export const Story: React.FC<StoryProps> = (p) => {
  useFonts();
  const {width: W, height: H} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: PAPER}}>
      {p.shots.map((s, i) => (
        <Sequence key={i} from={Math.round(s.start * p.fps)} durationInFrames={Math.max(1, Math.round(s.dur * p.fps))}>
          {s.kind === 'board' ? <Board s={s} W={W} H={H} />
            : s.kind === 'split' ? <Split s={s} W={W} H={H} />
            : <SceneView s={s} W={W} H={H} dur={s.dur} />}
        </Sequence>
      ))}
      {(p.cameos ?? []).map((c, i) => (
        <Sequence key={'c' + i} from={Math.round(c.t * p.fps)} durationInFrames={Math.max(1, Math.round(c.dur * p.fps))}>
          <CameoView c={c} W={W} H={H} />
        </Sequence>
      ))}
      {p.audio ? <Audio src={staticFile(p.audio)} /> : null}
      {p.sfx ? <Audio src={staticFile(p.sfx)} volume={0.5} /> : null}
    </AbsoluteFill>
  );
};
