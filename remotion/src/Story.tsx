import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, FONT, useFonts} from './ui';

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
export type Cameo = {t: number; dur: number; src: string; side: 'left' | 'right'; flip?: boolean; small?: boolean};
export type StoryProps = {fps: number; width: number; height: number; duration: number; audio?: string; sfx?: string;
  shots: Shot[]; cameos?: Cameo[]; brand?: {name?: string}};

const INK = '#1C1A2E';
const PAPER = '#FBF8F1';
const GOLD = '#FFC93C';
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

const LabelView: React.FC<{lb: Label; W: number; H: number}> = ({lb, W, H}) => {
  const {f, fps} = useT();
  const {k, o, on} = appear(f, fps, lb.t ?? 0);
  if (!on) return null;
  return (
    <div style={{position: 'absolute', left: lb.x * W, top: lb.y * H, zIndex: 5, opacity: o,
      transform: `translate(-50%, -50%) rotate(${lb.rot ?? -2}deg) scale(${0.5 + 0.5 * k})`,
      fontFamily: FONT, fontWeight: 900, fontSize: lb.size ?? 64, lineHeight: 1.05, color: INK, whiteSpace: 'pre',
      background: lb.color ?? GOLD, padding: '12px 26px', borderRadius: 20, border: `5px solid ${INK}`,
      boxShadow: `0 8px 0 ${INK}`, textAlign: 'center'}}>{lb.text}</div>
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
  const ic = size === 'xl' ? 460 : size === 'md' ? 300 : 210;
  const bs = size === 'xl' ? 150 : size === 'md' ? 104 : 88;
  const big = it.big ?? '';
  const fs = big.length > 10 ? bs * 0.62 : big.length > 7 ? bs * 0.8 : bs;
  return (
    <div style={{display: 'flex', flexDirection: dir === 'col' ? 'column' : 'row', alignItems: 'center', gap: dir === 'col' ? 10 : 34,
      opacity: o, transform: `scale(${0.55 + 0.45 * k})`, flex: dir === 'col' ? 1 : undefined}}>
      {it.icon ? <Img src={staticFile(it.icon)} style={{height: ic, width: ic, objectFit: 'contain'}} /> : null}
      <div style={{display: 'flex', flexDirection: 'column', alignItems: dir === 'col' ? 'center' : 'flex-start'}}>
        {big ? <div style={{fontFamily: FONT, fontWeight: 900, fontSize: fs, color: it.color ?? accent, lineHeight: 1,
          whiteSpace: 'nowrap', WebkitTextStroke: `3px ${INK}`, textShadow: `0 6px 0 ${INK}`}}>
          <Counted value={big} t0={it.t} count={it.count} /></div> : null}
        {it.text ? <div style={{fontFamily: FONT, fontWeight: 800, fontSize: (size === 'xl' ? 60 : 48) * (big ? 1 : 1.4), color: INK, lineHeight: 1.12,
          marginTop: 12, textAlign: dir === 'col' ? 'center' : 'left', maxWidth: dir === 'col' ? 820 : 560}}>{it.text}</div> : null}
      </div>
    </div>
  );
};

const Board: React.FC<{s: Shot; W: number; H: number}> = ({s, W, H}) => {
  const {f, fps} = useT();
  const items = s.items ?? [];
  const lay = s.layout ?? (items.length <= 1 ? 'single' : items.length === 2 ? 'row' : 'list');
  const accent = s.accent ?? '#2E9D5B';
  const tk = spring({frame: f - Math.round((s.titleT ?? 0) * fps), fps, config: {damping: 13, stiffness: 160}});
  const src = s.source ? interpolate(f, [fps * 0.6, fps * 0.9], [0, 1], clamp) : 0;
  return (
    <AbsoluteFill style={{background: PAPER}}>
      {/* lưới chấm mờ như giấy kẻ */}
      <AbsoluteFill style={{backgroundImage: 'radial-gradient(#E4DDCB 2.4px, transparent 2.6px)', backgroundSize: '44px 44px', opacity: 0.8}} />
      {s.title ? (
        <div style={{position: 'absolute', top: 210, left: 60, right: SAFE_R, textAlign: 'center', opacity: Math.min(1, tk * 1.5),
          transform: `translateY(${(1 - tk) * -40}px)`}}>
          <span style={{fontFamily: FONT, fontWeight: 900, fontSize: 82, lineHeight: 1.12, color: INK,
            backgroundImage: `linear-gradient(transparent 58%, ${GOLD} 58%, ${GOLD} 92%, transparent 92%)`, padding: '0 12px',
            boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>{s.title}</span>
        </div>
      ) : null}
      <div style={{position: 'absolute', top: s.title ? 420 : 260, bottom: SAFE_B, left: 60, right: SAFE_R,
        display: 'flex', flexDirection: lay === 'row' ? 'row' : 'column', alignItems: lay === 'row' ? 'center' : lay === 'single' ? 'center' : 'flex-start',
        justifyContent: 'center', gap: lay === 'list' || lay === 'steps' ? 46 : 30}}>
        {items.map((it, i) => (
          <React.Fragment key={i}>
            {lay === 'steps' && i > 0 && f >= Math.round(it.t * fps) ? (
              <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 70, color: INK, marginLeft: 90, marginTop: -30, marginBottom: -30}}>↓</div>
            ) : null}
            <ItemView it={it} accent={accent} size={lay === 'single' ? 'xl' : lay === 'row' ? 'md' : 'sm'} dir={lay === 'row' || lay === 'single' ? 'col' : 'row'} />
          </React.Fragment>
        ))}
      </div>
      {s.source ? (
        <div style={{position: 'absolute', left: 60, right: SAFE_R, bottom: SAFE_B - 70, fontFamily: FONT, fontWeight: 600, fontSize: 30,
          color: '#8A8577', opacity: src}}>Nguồn: {s.source}</div>
      ) : null}
    </AbsoluteFill>
  );
};

type HalfSpec = SceneSpec & {label?: string; labelColor?: string; labelT?: number};
const HalfLabel: React.FC<{s: HalfSpec; top: boolean}> = ({s, top}) => {
  const {f, fps} = useT();
  const {k, o, on} = appear(f, fps, s.labelT ?? 0.2);
  if (!on || !s.label) return null;
  return (
    <div style={{position: 'absolute', left: 50, top: top ? 190 : 40, fontFamily: FONT, fontWeight: 900, fontSize: 58, color: INK, opacity: o,
      transform: `scale(${0.5 + 0.5 * k}) rotate(-2deg)`, transformOrigin: '0% 50%',
      background: s.labelColor ?? GOLD, padding: '8px 24px', borderRadius: 16, border: `5px solid ${INK}`, boxShadow: `0 6px 0 ${INK}`}}>{s.label}</div>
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
  const size = c.small ? 380 : 560;
  const left = c.side === 'left';
  return (
    <div style={{position: 'absolute', bottom: c.small ? SAFE_B - 330 : SAFE_B - 200, [left ? 'left' : 'right']: left ? -40 : SAFE_R - 70, height: size, zIndex: 20,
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
