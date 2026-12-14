import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, DISPLAY_FONT, FONT, useFonts} from './ui';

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
export type LabelStyle = 'clean' | 'sticker';
export type Label = {text: string; x: number; y: number; t?: number; color?: string; size?: number; rot?: number; style?: LabelStyle};
export type SceneSpec = {set?: string; tint?: string; things?: Thing[]; labels?: Label[]; zoom?: 'in' | 'out' | 'none'; focus?: [number, number]};
export type Item = {t: number; icon?: string; big?: string; text?: string; count?: boolean; color?: string;
  state?: 'done' | 'now' | 'new' | 'locked'; num?: number};   // Trọng 14/12: ô tổng hợp (story_recap.py)
export type Chip = {text: string; t: number};
export type Shot = {start: number; dur: number; kind: 'scene' | 'board' | 'split' | 'subscribe'} & SceneSpec & {
  title?: string; items?: Item[]; layout?: 'single' | 'row' | 'list' | 'steps'; source?: string; accent?: string;
  top?: HalfSpec; bottom?: HalfSpec; titleT?: number;
  bg?: string; kicker?: string;   // bảng: phông mờ của phần + nhãn nhỏ phía trên tiêu đề (story_recap.py)
  chips?: Chip[]; likeT?: number; subT?: number; note?: string;   // subscribe: cảnh kết kêu gọi đăng ký
};
export type Cameo = {t: number; dur: number; src: string; side: 'left' | 'right'; flip?: boolean; small?: boolean};
export type Logo = {t: number; dur: number; ticker: string; name: string; slot?: number; src?: string};
export type StoryProps = {fps: number; width: number; height: number; duration: number; audio?: string; sfx?: string;
  shots: Shot[]; cameos?: Cameo[]; logos?: Logo[]; brand?: {name?: string}; labelStyle?: LabelStyle; motion?: string;
  timeline?: {years: number[]; marks: {t: number; year: number}[]} | null;
  brandIntro?: {t: number; dur: number; src: string} | null};
let LABEL_STYLE: LabelStyle = 'clean';   // Trọng 10/12: linh hoạt theo nội dung video
// Trọng 12/12 (video NVIDIA làm lại): kịch bản ghi "motion": "3d" thì bật chuyển động 3D đầy đủ: nhân vật xoay người
// bước vào bằng lò xo, đứng có độ dày như bìa cắt, lắc nhẹ quanh trục, bóng đổ dưới chân, lớp sâu gần xa chạy lệch
// theo máy quay, bụi sáng tiền cảnh, chuyển cảnh lật 3D. Không ghi cờ thì như cũ (video khác không đổi).
// Trọng 14/12 (xem NVDA lượt 8): nhân vật "như tờ giấy lắc lư sóng đánh" là không ổn. Ảnh nhân vật là ảnh phẳng, nên mọi kiểu
// xoay quanh trục dọc/ngang (rotateY, rotateX) và co giãn chiều cao (scaleY) đều làm ảnh méo như tờ giấy bị gió thổi.
// Từ nay chế độ 3D CHỈ dùng chuyển động của vật cứng: trượt, phóng to thu nhỏ, lệch lớp gần xa theo máy quay, bóng đổ, bụi sáng.
// Không xoay ảnh phẳng, không lật cảnh, không co giãn nhân vật. Test: tests/test_story_motion_1412.py.
let MOTION3D = false;
const CamCtx = React.createContext({pan: 0, yaw: 0});
const ease = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);

const INK = '#1C1A2E';
const PAPER = '#FBF8F1';
const GOLD = '#FFC93C';
// Trọng 04/12: cùng khuôn chạy cả short dọc 9:16 và video dài ngang 16:9. Story() đặt lại 3 giá trị này theo khung trước khi vẽ.
let SAFE_R = 130;        // mép phải bị nút của app che (short)
let SAFE_B = 380;        // mép dưới bị tên kênh, mô tả che (short)
let WIDE = false;        // khung ngang (video dài)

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

const Thing3D: React.FC<{th: Thing; W: number; H: number}> = ({th, W, H}) => {
  const {f, fps, t} = useT();
  const cam = React.useContext(CamCtx);
  const t0 = th.t ?? 0;
  const {o, on} = appear(f, fps, t0, th.out);
  if (!on) return null;
  // vào cảnh bằng lò xo mềm: trượt hoặc phóng lên, KHÔNG xoay (ảnh phẳng xoay là méo như tờ giấy)
  const kk = spring({frame: f - Math.round(t0 * fps), fps, config: {damping: 15, stiffness: 120, mass: 0.9}});
  const seed = th.x * 11.3 + th.y * 7.1;
  const depth = Math.min(1, Math.max(0, (th.y - 0.45) / 0.55));   // 0 xa (chân cao trên khung), 1 gần (chân sát đáy)
  const a = th.anim ?? 'pop';
  let tx = 0, ty = 0, rz = th.rot ?? 0, sc = 1;
  if (a === 'pop' || a === 'none') sc = 0.82 + 0.18 * kk;
  if (a === 'left') tx = (1 - kk) * -W * 0.6;
  if (a === 'right') tx = (1 - kk) * W * 0.6;
  if (a === 'up') ty = (1 - kk) * H * 0.35;
  if (a === 'drop') ty = (1 - kk) * -H * 0.55;
  const g = Math.max(0, t - t0);
  const idle = th.idle ?? 'breathe';
  let by = 0;   // đứng yên: chỉ nhích lên xuống rất nhẹ cả khối, không co giãn hình
  if (idle === 'float') by = Math.sin(g * 1.4 + seed) * 5;
  if (idle === 'bounce') by = -Math.abs(Math.sin(g * 2.0 + seed)) * 3;
  if (idle === 'shake') rz += Math.sin(g * 10) * 0.6;
  const h = th.h * H;
  const parX = cam.pan * (0.35 + depth * 1.25);
  const lift = Math.max(0, -(ty + by)) / (H * 0.3);
  return (
    <>
      <div style={{position: 'absolute', left: th.x * W + tx + parX, top: th.y * H - h * 0.015, width: h * 0.62, height: h * 0.085,
        zIndex: (th.z ?? 1) - 0.5, opacity: o * Math.min(1, kk * 1.3) * Math.max(0.15, 1 - lift),
        transform: `translate(-50%, -50%) scale(${(0.7 + 0.3 * kk) * (1 - 0.35 * Math.min(1, lift))})`,
        background: 'radial-gradient(ellipse at 50% 50%, rgba(12, 14, 30, 0.42) 0%, rgba(12, 14, 30, 0.18) 45%, rgba(12, 14, 30, 0) 72%)',
        filter: 'blur(2px)'}} />
      <div style={{position: 'absolute', left: th.x * W, top: th.y * H, height: h, zIndex: th.z ?? 1, opacity: o,
        transform: `translate(-50%, -100%) translate(${tx + parX}px, ${ty + by}px) rotate(${rz}deg) scale(${sc})`,
        transformOrigin: '50% 100%'}}>
        <Img src={staticFile(th.src)} style={{height: h, transform: th.flip ? 'scaleX(-1)' : undefined,
          filter: 'drop-shadow(0 18px 22px rgba(10, 14, 30, 0.38))'}} />
      </div>
    </>
  );
};

const ThingView: React.FC<{th: Thing; W: number; H: number}> = ({th, W, H}) => {
  const {f, fps, t} = useT();
  const t0 = th.t ?? 0;
  const {k, o, on} = appear(f, fps, t0, th.out);
  if (MOTION3D) return <Thing3D th={th} W={W} H={H} />;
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
  if (idle === 'breathe') sy = 1 + 0.01 * Math.sin(g * 2.6);
  if (idle === 'bounce') sy = 1 + 0.012 * Math.sin(g * 2.4);   // Trọng 09/12: bỏ nhảy tưng tưng gây chóng mặt
  if (idle === 'shake') r += Math.sin(g * 10) * 0.5;
  if (idle === 'float') by = Math.sin(g * 1.8) * 5;
  const h = th.h * H;
  const enterZ = (k - 1) * 70;
  const enterRotY = (1 - k) * (th.x < 0.5 ? -14 : 14);
  return (
    <div style={{position: 'absolute', left: th.x * W, top: th.y * H, height: h, zIndex: th.z ?? 1, opacity: o,
      transform: `perspective(1000px) translate(-50%, -100%) translate3d(${tx}px, ${ty + by}px, ${enterZ}px) rotate(${r}deg) rotateY(${enterRotY}deg) scale(${sc}) scaleY(${sy})`,
      transformOrigin: '50% 100%', transformStyle: 'preserve-3d'}}>
      <Img src={staticFile(th.src)} style={{height: h, transform: th.flip ? 'scaleX(-1)' : undefined,
        filter: 'drop-shadow(0 20px 26px rgba(10, 14, 30, 0.45))'}} />
    </div>
  );
};

const LabelView: React.FC<{lb: Label; W: number; H: number}> = ({lb, W, H}) => {
  const {f, fps} = useT();
  const {k, o, on} = appear(f, fps, lb.t ?? 0);
  if (!on) return null;
  const accent = lb.color ?? GOLD;
  if ((lb.style ?? LABEL_STYLE) === 'sticker') return (
    <div style={{position: 'absolute', left: lb.x * W, top: lb.y * H, zIndex: 5, opacity: o,
      transform: `translate(-50%, -50%) rotate(${lb.rot ?? 0}deg) scale(${0.5 + 0.5 * k})`,
      fontFamily: FONT, fontWeight: 800, fontSize: lb.size ?? 62, lineHeight: 1.08, color: INK, whiteSpace: 'pre',
      background: accent, padding: '12px 26px', borderRadius: 20, border: `5px solid ${INK}`,
      boxShadow: `0 8px 0 ${INK}`, textAlign: 'center'}}>{lb.text}</div>
  );
  const txtCol = accent.toUpperCase() === '#FFFFFF' ? '#F8FAFC' : accent;
  const enterRx = (1 - k) * 24;
  return (
    <div style={{position: 'absolute', left: lb.x * W, top: lb.y * H, zIndex: 5, opacity: o,
      transform: `translate(-50%, -50%) translateY(${enterRx * 2}px) scale(${0.86 + 0.14 * k})`,
      fontFamily: FONT, fontWeight: 800, fontSize: lb.size ?? 58, lineHeight: 1.12, letterSpacing: '0.015em',
      color: txtCol, whiteSpace: 'pre',
      background: 'rgba(17, 19, 32, 0.93)', padding: '14px 30px', borderRadius: 14,
      border: '1.5px solid rgba(255, 255, 255, 0.18)', borderLeft: `8px solid ${accent}`,
      boxShadow: '0 20px 44px rgba(6, 8, 20, 0.56)', textShadow: '0 2px 10px rgba(0, 0, 0, 0.38)',
      textAlign: 'center'}}>{lb.text}</div>
  );
};

// bụi sáng tiền cảnh (gần máy quay nhất): trôi chậm, lệch nhanh nhất theo máy quay, cho cảm giác có không khí và chiều sâu
const Dust: React.FC<{W: number; H: number; pan: number}> = ({W, H, pan}) => {
  const {t} = useT();
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {Array.from({length: 14}).map((_, i) => {
        const r = (n: number) => { const v = Math.sin(i * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v); };
        const size = 6 + r(1) * 16;
        const x = r(2) * W + pan * (0.6 + r(3)) + Math.sin(t * 0.4 + i) * 12;
        const y = ((r(4) * H - t * (8 + r(5) * 14)) % H + H) % H;
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(255, 246, 214, 0.75) 0%, rgba(255, 246, 214, 0) 70%)',
          opacity: 0.25 + 0.3 * r(6), filter: `blur(${1 + r(7) * 2}px)`}} />;
      })}
    </AbsoluteFill>
  );
};

// Trọng 11/12: Camera 3D Parallax tách lớp chiều sâu (nền lùi xa, nhân vật nổi gần di chuyển nhanh hơn, chữ nổi HUD)
const SceneView: React.FC<{s: SceneSpec; W: number; H: number; dur: number; isHook?: boolean}> = ({s, W, H, dur, isHook}) => {
  const {t} = useT();
  const p = Math.min(1, t / Math.max(0.5, dur));
  const zoomAmp = (isHook ? 0.12 : 0.085) * (MOTION3D ? 1.25 : 1);
  const z = s.zoom === 'none' ? (isHook ? 1 + 0.04 * p : 1.01 + 0.02 * p) : s.zoom === 'out' ? 1.02 + zoomAmp * (1 - p) : 1.02 + zoomAmp * p;
  const dir = s.zoom === 'out' ? -1 : 1;
  const m3 = MOTION3D ? 1.7 : 1;   // 12/12: chế độ 3D máy quay lượn rộng hơn, lớp gần xa lệch rõ hơn
  const sweep = MOTION3D ? -1 + 2 * ease(p * 1.05) : -1 + 2 * p;
  const yaw = (isHook ? 2.6 : 1.8) * dir * sweep * m3;
  const pitch = (isHook ? 1.4 : 0.9) * (1 - 2 * p) * m3;
  const bgPanX = (isHook ? 22 : 14) * dir * sweep * m3;
  const fgPanX = bgPanX * 1.9;
  const [fx, fy] = s.focus ?? [0.5, 0.6];
  const lightX = 42 + 16 * p;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: s.tint ?? '#DDE7FA', perspective: 1400, perspectiveOrigin: '50% 48%'}}>
      {/* Lớp nền (xa): phóng nhẹ 1.08 để xoay 3D không hở mép, di chuyển chậm hơn tiền cảnh */}
      <AbsoluteFill style={{
        transform: MOTION3D   // 14/12: chế độ 3D chỉ trượt và phóng, không xoay phông
          ? `translate(${bgPanX}px, 0px) scale(${z * 1.08})`
          : `translate3d(${bgPanX}px, 0px, -60px) rotateY(${yaw * 0.55}deg) rotateX(${pitch * 0.55}deg) scale(${z * 1.08})`,
        transformOrigin: `${fx * 100}% ${fy * 100}%`,
      }}>
        {s.set ? <Img src={staticFile(s.set)} style={{width: '100%', height: '100%', objectFit: 'cover',
          filter: isHook ? 'contrast(1.04) saturate(1.07)' : 'contrast(1.02) saturate(1.03)'}} /> : null}
      </AbsoluteFill>
      {/* Lớp tiền cảnh (nhân vật & đạo cụ): tách chiều sâu gần hơn, parallax nhanh hơn tạo cảm giác 3D rõ nét */}
      <AbsoluteFill style={{
        transform: MOTION3D
          ? `translate(${bgPanX * 1.2}px, 0px) scale(${z * (1.02 + 0.025 * p)})`
          : `translate3d(${fgPanX}px, 0px, 35px) rotateY(${yaw * 0.85}deg) rotateX(${pitch * 0.7}deg) scale(${z * 1.02})`,
        transformOrigin: `${fx * 100}% ${fy * 100}%`,
        transformStyle: 'preserve-3d',
      }}>
        <CamCtx.Provider value={{pan: MOTION3D ? fgPanX - bgPanX * 1.2 : 0, yaw: 0}}>
          {(s.things ?? []).map((th, i) => <ThingView key={i} th={th} W={W} H={H} />)}
        </CamCtx.Provider>
      </AbsoluteFill>
      {MOTION3D ? <Dust W={W} H={H} pan={fgPanX * 1.6} /> : null}
      {/* Ánh sáng điện ảnh quét nhẹ theo góc máy 3D */}
      <AbsoluteFill style={{
        pointerEvents: 'none',
        background: isHook
          ? `radial-gradient(ellipse at ${lightX}% 44%, rgba(255, 248, 220, 0.14) 0%, rgba(12, 16, 34, 0.30) 100%)`
          : `radial-gradient(ellipse at ${lightX}% 48%, rgba(255, 250, 235, 0.07) 0%, rgba(12, 16, 34, 0.22) 100%)`,
      }} />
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
      opacity: o, transform: MOTION3D ? `scale(${0.7 + 0.3 * k})` : `perspective(900px) rotateX(${(1 - k) * 20}deg) scale(${0.7 + 0.3 * k})`, flex: dir === 'col' ? 1 : undefined}}>
      {it.icon ? (MOTION3D ? (
        <div style={{height: ic, width: ic, display: 'flex', justifyContent: 'center', alignItems: 'flex-end', transformStyle: 'preserve-3d',
          transform: `translateY(${Math.sin((f / fps) * 1.4 + ic) * 4}px)`}}>
          <Img src={staticFile(it.icon)} style={{height: ic, width: ic, objectFit: 'contain',
            filter: 'drop-shadow(0 16px 24px rgba(15, 20, 40, 0.22))'}} />
        </div>
      ) : <Img src={staticFile(it.icon)} style={{height: ic, width: ic, objectFit: 'contain',
        filter: 'drop-shadow(0 16px 24px rgba(15, 20, 40, 0.22))'}} />) : null}
      <div style={{display: 'flex', flexDirection: 'column', alignItems: dir === 'col' ? 'center' : 'flex-start'}}>
        {big ? <div style={{fontFamily: DISPLAY_FONT.barlow, fontWeight: 900, fontSize: fs * 1.08, color: it.color ?? accent, lineHeight: 1,
          letterSpacing: '-0.01em', whiteSpace: 'nowrap', textShadow: '0 6px 18px rgba(18, 22, 42, 0.18)'}}>
          <Counted value={big} t0={it.t} count={it.count} /></div> : null}
        {it.text ? <div style={{fontFamily: FONT, fontWeight: 800, fontSize: (size === 'xl' ? 60 : 48) * (big ? 1 : 1.4), color: INK, lineHeight: 1.12,
          marginTop: 12, textAlign: dir === 'col' ? 'center' : 'left', maxWidth: dir === 'col' ? 820 : 560}}>{it.text}</div> : null}
      </div>
    </div>
  );
};

// Trọng 14/12 ("phần tổng hợp từng phần đang nhạt"): ô bài học kiểu thẻ sưu tập. done: đã học, dấu ✓ xanh.
// now: phần sắp kể, ảnh sáng + dấu ? vàng. new: vừa học xong, viền vàng sáng + dấu ✓ bật ra. locked: còn bóng đen + "?".
// Chỉ phóng to thu nhỏ, không xoay ảnh phẳng (Trọng 14/12 ghét kiểu tờ giấy lắc).
const RecapCard: React.FC<{it: Item; accent: string; w: number}> = ({it, accent, w}) => {
  const {f, fps} = useT();
  const {k, o, on} = appear(f, fps, it.t);
  if (!on) return null;
  const st = it.state ?? 'done';
  const hot = st === 'new' || st === 'now';
  const tick = st === 'new' ? spring({frame: f - Math.round((it.t + 0.35) * fps), fps, config: {damping: 9, stiffness: 190, mass: 0.6}}) : 1;
  const glow = hot ? 0.5 + 0.5 * Math.sin((f / fps) * 3.2) : 0;
  const ic = Math.round(w * 0.62);
  const dim = st === 'locked';
  return (
    <div style={{width: w, opacity: o * (dim ? 0.82 : 1), transform: `scale(${(0.72 + 0.28 * k) * (hot ? 1.06 : 0.96)})`,
      background: '#FFFFFF', border: `6px solid ${st === 'new' ? GOLD : INK}`, borderRadius: 34, padding: '26px 22px 30px',
      boxShadow: hot ? `0 0 ${24 + 22 * glow}px rgba(255, 201, 60, ${0.55 + 0.3 * glow}), 0 10px 0 ${INK}` : `0 10px 0 ${INK}`,
      display: 'flex', flexDirection: 'column', alignItems: 'center', position: 'relative'}}>
      {it.num != null ? (
        <div style={{position: 'absolute', top: -30, left: -22, width: 74, height: 74, borderRadius: 999, background: dim ? '#CFC9BA' : accent,
          border: `5px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: DISPLAY_FONT.barlow, fontWeight: 900, fontSize: 44, color: '#FFFFFF'}}>{it.num}</div>
      ) : null}
      <div style={{height: ic, width: ic, position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        {it.icon ? <Img src={staticFile(it.icon)} style={{height: ic, width: ic, objectFit: 'contain',
          filter: dim ? 'brightness(0) opacity(0.22)' : 'drop-shadow(0 14px 20px rgba(15, 20, 40, 0.22))'}} /> : null}
        {dim || st === 'now' ? (
          <div style={{position: 'absolute', fontFamily: DISPLAY_FONT.barlow, fontWeight: 900, fontSize: ic * 0.55, lineHeight: 1,
            color: dim ? INK : GOLD, WebkitTextStroke: dim ? undefined : `6px ${INK}`, paintOrder: 'stroke',
            right: dim ? undefined : -6, top: dim ? undefined : -10, transform: `scale(${dim ? 1 : 0.6 + 0.08 * glow})`}}>?</div>
        ) : null}
        {st === 'done' || st === 'new' ? (
          <div style={{position: 'absolute', right: -8, top: -8, width: 92, height: 92, borderRadius: 999, background: '#2E9D5B',
            border: `5px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#FFFFFF',
            fontFamily: FONT, fontWeight: 900, fontSize: 58, transform: `scale(${st === 'new' ? tick : 0.8})`}}>✓</div>
        ) : null}
      </div>
      <div style={{fontFamily: FONT, fontWeight: 800, fontSize: Math.round(w * 0.088), lineHeight: 1.14, color: dim ? '#8A8577' : INK,
        textAlign: 'center', marginTop: 16, minHeight: Math.round(w * 0.2)}}>{it.text}</div>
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
  const bp = Math.min(1, f / Math.max(1, s.dur * fps));
  return (
    <AbsoluteFill style={{background: PAPER, ...(MOTION3D ? {transform: `scale(${1.02 + 0.03 * bp})`} : {})}}>
      {s.bg ? (<>
        {/* phông của chính phần đang kể, làm mờ, phủ lớp giấy mờ để chữ và thẻ vẫn đọc rõ */}
        <Img src={staticFile(s.bg)} style={{position: 'absolute', inset: -40, width: W + 80, height: H + 80, objectFit: 'cover',
          filter: 'blur(14px) saturate(1.1)', transform: `scale(${1.04 + 0.04 * bp})`}} />
        <AbsoluteFill style={{background: 'rgba(251, 248, 241, 0.62)'}} />
      </>) : (
      /* lưới chấm mờ như giấy kẻ */
      <AbsoluteFill style={{backgroundImage: 'radial-gradient(#E4DDCB 2.4px, transparent 2.6px)', backgroundSize: '44px 44px', opacity: 0.8}} />
      )}
      {s.kicker ? (
        <div style={{position: 'absolute', top: (WIDE ? 70 : 210) - 58, left: 0, right: 0, display: 'flex', justifyContent: 'center',
          opacity: Math.min(1, tk * 1.5), transform: `scale(${0.8 + 0.2 * Math.min(1, tk)})`}}>
          <span style={{fontFamily: FONT, fontWeight: 900, fontSize: 34, letterSpacing: '0.06em', color: '#FFFFFF', background: INK,
            padding: '6px 22px', borderRadius: 999, textTransform: 'uppercase'}}>{s.kicker}</span>
        </div>
      ) : null}
      {s.title ? (
        <div style={{position: 'absolute', top: WIDE ? 70 : 210, left: 60, right: SAFE_R, textAlign: 'center', opacity: Math.min(1, tk * 1.5),
          transform: `translateY(${(1 - tk) * -40}px)`}}>
          <span style={{fontFamily: FONT, fontWeight: 800, fontSize: 76, lineHeight: 1.15, letterSpacing: '-0.015em', color: INK,
            borderBottom: `7px solid ${GOLD}`, padding: '0 10px 6px 10px',
            boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>{s.title}</span>
        </div>
      ) : null}
      <div style={{position: 'absolute', top: s.title ? (WIDE ? 230 : 420) : (WIDE ? 90 : 260), bottom: SAFE_B, left: 60, right: SAFE_R,
        display: 'flex', flexDirection: lay === 'row' || (WIDE && lay === 'list') ? 'row' : 'column', alignItems: lay === 'row' ? 'center' : lay === 'single' ? 'center' : 'flex-start',
        justifyContent: 'center', gap: lay === 'list' || lay === 'steps' ? 46 : 30}}>
        {items.map((it, i) => (
          <React.Fragment key={i}>
            {lay === 'steps' && i > 0 && f >= Math.round(it.t * fps) ? (
              <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 70, color: INK, marginLeft: 90, marginTop: -30, marginBottom: -30}}>↓</div>
            ) : null}
            {it.state ? <RecapCard it={it} accent={accent} w={Math.min(WIDE ? 470 : 300, Math.floor((W - 260) / Math.max(1, items.length)) - 40)} />
              : <ItemView it={it} accent={accent} size={lay === 'single' ? 'xl' : lay === 'row' ? 'md' : 'sm'}
              dir={lay === 'row' || lay === 'single' || (WIDE && lay === 'list') ? 'col' : 'row'} />}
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
  const accent = s.labelColor ?? GOLD;
  if (LABEL_STYLE === 'sticker') return (
    <div style={{position: 'absolute', left: 50, top: WIDE ? 60 : top ? 190 : 40, fontFamily: FONT, fontWeight: 800, fontSize: 56, color: INK, opacity: o,
      transform: `scale(${0.5 + 0.5 * k})`, transformOrigin: '0% 50%',
      background: accent, padding: '8px 24px', borderRadius: 16, border: `5px solid ${INK}`, boxShadow: `0 6px 0 ${INK}`}}>{s.label}</div>
  );
  return (
    <div style={{position: 'absolute', left: 48, top: WIDE ? 56 : top ? 190 : 40, fontFamily: FONT, fontWeight: 800, fontSize: 52,
      letterSpacing: '0.015em', color: '#F8FAFC', opacity: o,
      transform: `scale(${0.86 + 0.14 * k}) rotate(0deg)`, transformOrigin: '0% 50%',
      background: 'rgba(17, 19, 32, 0.92)', padding: '12px 26px', borderRadius: 12,
      border: '1.5px solid rgba(255, 255, 255, 0.16)', borderLeft: `8px solid ${accent}`,
      boxShadow: '0 12px 30px rgba(8, 10, 22, 0.45)'}}>{s.label}</div>
  );
};
const Half: React.FC<{s: HalfSpec; W: number; H: number; dur: number; top: boolean}> = ({s, W, H, dur, top}) => (
  // khung dọc: chia trên/dưới; khung ngang (video dài): chia trái/phải
  <div style={WIDE ? {position: 'absolute', top: 0, bottom: 0, left: top ? 0 : W / 2, width: W / 2, overflow: 'hidden'}
    : {position: 'absolute', left: 0, right: 0, top: top ? 0 : H / 2, height: H / 2, overflow: 'hidden'}}>
    <div style={WIDE ? {position: 'absolute', top: 0, left: -W / 4, width: W, height: H} : {position: 'absolute', left: 0, top: -H / 4, width: W, height: H}}>
      <SceneView s={s} W={W} H={H} dur={dur} />
    </div>
    <HalfLabel s={s} top={top} />
  </div>
);

const Split: React.FC<{s: Shot; W: number; H: number}> = ({s, W, H}) => {
  // Trọng 08/12: bỏ khoảng hở nudge để không bị vạch đen giữa màn hình ở khung đầu, dùng đường chia mảnh sáng
  return (
    <AbsoluteFill style={{background: PAPER}}>
      <div style={{position: 'absolute', inset: 0}}>
        {s.top ? <Half s={s.top} W={W} H={H} dur={s.dur} top /> : null}
      </div>
      <div style={{position: 'absolute', inset: 0}}>
        {s.bottom ? <Half s={s.bottom} W={W} H={H} dur={s.dur} top={false} /> : null}
      </div>
      <div style={WIDE ? {position: 'absolute', top: 0, bottom: 0, left: W / 2 - 2, width: 4, background: PAPER}
        : {position: 'absolute', left: 0, right: 0, top: H / 2 - 2, height: 4, background: PAPER}} />
    </AbsoluteFill>
  );
};


// Trọng 04/12: cảnh kết kêu gọi like + đăng ký phải cho người xem thấy GIÁ TRỊ (đăng ký thì được gì), không chỉ "nhớ sub nhé".
// Bố cục: tiêu đề lời hứa, 3 thẻ lợi ích bật ra đúng lúc giọng đọc nhắc tới, ngón cái like bật ở chữ "Like",
// nút ĐĂNG KÝ bị con trỏ bấm đúng lúc đọc "đăng ký" thì chuyển thành ĐÃ ĐĂNG KÝ + chuông lắc. Nhân vật đứng dưới.
// Không dùng logo YouTube (luật: không logo thương hiệu thật), nút đỏ chung chung.
const RED = '#E5383B';
const ThumbIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path fill={color} stroke={INK} strokeWidth={1.1} strokeLinejoin="round"
    d="M1 21h4V9H1v12zm22-11c0-1.1-.9-2-2-2h-6.31l.95-4.57.03-.32c0-.41-.17-.79-.44-1.06L14.17 1 7.59 7.59C7.22 7.95 7 8.45 7 9v10c0 1.1.9 2 2 2h9c.83 0 1.54-.5 1.84-1.22l3.02-7.05c.09-.23.14-.47.14-.73v-2z" /></svg>
);
const BellIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path fill={color} stroke={INK} strokeWidth={1.1} strokeLinejoin="round"
    d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.89 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z" /></svg>
);
const Cursor: React.FC<{size: number}> = ({size}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path fill="#FFFFFF" stroke={INK} strokeWidth={1.4} strokeLinejoin="round"
    d="M5 2 L5 19 L9.2 15.2 L12 21.5 L15 20.2 L12.3 14 L18 14 Z" /></svg>
);

const Subscribe: React.FC<{s: Shot; W: number; H: number}> = ({s, W, H}) => {
  const {f, fps, t} = useT();
  const chips = s.chips ?? [];
  const subT = s.subT ?? Math.max(0.8, s.dur * 0.6);
  const likeT = s.likeT ?? Math.max(0.5, subT - 0.8);
  const click = subT + 0.45;                       // con trỏ tới nơi rồi mới bấm
  const done = t >= click;
  const curK = interpolate(t, [subT - 0.25, click], [0, 1], {...clamp, easing: (x) => 1 - Math.pow(1 - x, 3)});
  const press = done ? 1 - 0.08 * Math.max(0, 1 - (t - click) * 6) : 1;
  const btnK = spring({frame: f - Math.round(Math.max(0, likeT - 0.3) * fps), fps, config: {damping: 12, stiffness: 160}});
  const likeK = spring({frame: f - Math.round(likeT * fps), fps, config: {damping: 9, stiffness: 180, mass: 0.6}});
  const ring = done ? Math.sin((t - click) * 30) * 18 * Math.max(0, 1 - (t - click) * 1.2) : 0;
  const btnY = chips.length ? H * 0.545 : H * 0.36;   // không có thẻ lợi ích thì nút lên gần tiêu đề
  return (
    <AbsoluteFill>
      <SceneView s={s} W={W} H={H} dur={s.dur} />
      {s.title ? <LabelView lb={{text: s.title, x: 0.45, y: chips.length ? 0.105 : 0.22, size: chips.length ? 70 : 96, t: 0}} W={W} H={H} /> : null}
      <div style={{position: 'absolute', left: 70, right: SAFE_R + 10, top: H * 0.165, display: 'flex', flexDirection: 'column', gap: 22, zIndex: 6}}>
        {chips.map((c, i) => {
          const {k, o, on} = appear(f, fps, c.t);
          if (!on) return null;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, opacity: o, transform: `translateX(${(1 - k) * -120}px)`,
              background: PAPER, border: `5px solid ${INK}`, borderRadius: 22, boxShadow: `0 7px 0 ${INK}`, padding: '16px 26px'}}>
              <div style={{width: 62, height: 62, borderRadius: 999, background: '#2E9D5B', border: `4px solid ${INK}`, flexShrink: 0,
                display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#FFFFFF', fontFamily: FONT, fontWeight: 900, fontSize: 40}}>✓</div>
              <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 52, color: INK, lineHeight: 1.1}}>{c.text}</div>
            </div>
          );
        })}
      </div>
      {/* like + nút đăng ký + chuông */}
      <div style={{position: 'absolute', left: 0, width: W - SAFE_R + 60, top: btnY, display: 'flex', justifyContent: 'center', alignItems: 'center',
        gap: 26, zIndex: 7, opacity: Math.min(1, btnK * 1.5), transform: `translateY(${(1 - btnK) * 80}px)`}}>
        <div style={{transform: `scale(${likeK}) rotate(${(1 - likeK) * -40}deg)`, background: PAPER, borderRadius: 999, padding: 18,
          border: `5px solid ${INK}`, boxShadow: `0 7px 0 ${INK}`, display: 'flex'}}>
          <ThumbIcon size={96} color={t >= likeT ? '#4F8DF5' : '#FFFFFF'} />
        </div>
        <div style={{position: 'relative', transform: `scale(${press})`, background: done ? '#D7D9E0' : RED, color: done ? INK : '#FFFFFF',
          fontFamily: FONT, fontWeight: 900, fontSize: 70, padding: '22px 46px', borderRadius: 26, border: `5px solid ${INK}`,
          boxShadow: `0 8px 0 ${INK}`, whiteSpace: 'nowrap'}}>
          {done ? '✓ ĐÃ ĐĂNG KÝ' : 'ĐĂNG KÝ'}
          <div style={{position: 'absolute', right: -40 + (1 - curK) * -220, bottom: -70 + (1 - curK) * -260, opacity: Math.min(1, curK * 3)}}>
            <Cursor size={120} />
          </div>
        </div>
        <div style={{transform: `rotate(${ring}deg)`, transformOrigin: '50% 10%', display: 'flex'}}>
          <BellIcon size={110} color={done ? GOLD : '#FFFFFF'} />
        </div>
      </div>
      {s.note ? (
        <div style={{position: 'absolute', left: 60, right: SAFE_R, top: btnY + 200, textAlign: 'center', zIndex: 7, fontFamily: FONT, fontWeight: 700,
          fontSize: 34, color: '#FFFFFF', textShadow: `0 3px 0 ${INK}, 0 0 12px ${INK}`}}>{s.note}</div>
      ) : null}
    </AbsoluteFill>
  );
};

// Smart Penguin thò vào từ góc dưới, nghiêng người, rồi rút ra
const CameoView: React.FC<{c: Cameo; W: number; H: number}> = ({c, W, H}) => {
  const {f, fps, t} = useT();
  const inK = spring({frame: f, fps, config: {damping: 12, stiffness: 150}});
  const outK = interpolate(f, [c.dur * fps - 8, c.dur * fps], [0, 1], clamp);
  const k = inK - outK;
  const size = WIDE ? (c.small ? 300 : 420) : c.small ? 380 : 560;
  const left = c.side === 'left';
  return (
    <div style={{position: 'absolute', bottom: WIDE ? (c.small ? -50 : -60) : c.small ? SAFE_B - 330 : SAFE_B - 200, [left ? 'left' : 'right']: left ? -40 : SAFE_R - 70, height: size, zIndex: 20,
      transform: `translateY(${(1 - k) * (size + 260)}px) rotate(${(left ? 7 : -7) + Math.sin(t * 2.6) * 2}deg)`,
      transformOrigin: '50% 100%'}}>
      <Img src={staticFile(c.src)} style={{height: size, transform: c.flip ? 'scaleX(-1)' : undefined,
        filter: 'drop-shadow(0 10px 0 rgba(28,26,46,0.35))'}} />
    </div>
  );
};

// Trọng 04/12 (luật cứng): dự án nào được nhắc (coin, cổ phiếu, chỉ số) thì logo dự án đó bật ở góc trên, đúng lúc đọc tới tên.
// Huy hiệu giấy viền mực cùng nét với nhãn chữ; thiếu file logo thì hiện mã dự án trong vòng tròn.
const LogoView: React.FC<{lg: Logo}> = ({lg}) => {
  const {f, fps} = useT();
  const inK = spring({frame: f, fps, config: {damping: 10, stiffness: 190, mass: 0.6}});
  const outK = interpolate(f, [lg.dur * fps - 7, lg.dur * fps], [0, 1], clamp);
  const k = Math.max(0, inK - outK);
  const D = 118;
  const label = lg.name.length <= 14 ? lg.name : lg.ticker;
  return (
    // khung ngang: tiêu đề bảng nằm trên cùng, nên logo xuống góc dưới trái (Smart Penguin thò góc phải)
    <div style={{position: 'absolute', ...(WIDE ? {bottom: SAFE_B + 20} : {top: 64}), left: 50 + (lg.slot ?? 0) * (WIDE ? 290 : 330), zIndex: 25,
      display: 'flex', alignItems: 'center', gap: 16,
      padding: '10px 30px 10px 10px', background: PAPER, border: `6px solid ${INK}`, borderRadius: 999,
      boxShadow: `0 8px 0 ${INK}`, transform: `scale(${k * (WIDE ? 0.85 : 1)}) rotate(${(1 - k) * -12 - 2}deg)`, transformOrigin: WIDE ? '0% 100%' : '20% 50%', opacity: Math.min(1, k * 2)}}>
      <div style={{width: D, height: D, borderRadius: '50%', background: '#fff', border: `4px solid ${INK}`, overflow: 'hidden',
        display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        {lg.src ? <Img src={staticFile(lg.src)} style={{width: D - 14, height: D - 14, objectFit: 'contain'}} />
          : <span style={{fontFamily: FONT, fontWeight: 900, fontSize: lg.ticker.length > 4 ? 30 : 40, color: INK}}>{lg.ticker}</span>}
      </div>
      <span style={{fontFamily: FONT, fontWeight: 900, fontSize: 52, color: INK, whiteSpace: 'nowrap'}}>{label}</span>
    </div>
  );
};

// chuyển cảnh mượt nhanh (~4 khung hình) để đổi cảnh êm mắt, không cắt gắt
const ShotFade: React.FC<{active: boolean; children: React.ReactNode; dir?: number}> = ({active, children, dir = 1}) => {
  const {f} = useT();
  if (MOTION3D && active) {   // 14/12: bỏ kiểu lật cảnh 3D (cảnh phẳng lật trông như tờ giấy), thay bằng trượt nhẹ + mờ dần
    const q = ease(f / 7);
    return (
      <AbsoluteFill style={{opacity: interpolate(f, [0, 5], [0.3, 1], clamp),
        transform: `translateX(${(1 - q) * dir * 60}px) scale(${1.03 - 0.03 * q})`}}>{children}</AbsoluteFill>
    );
  }
  const op = active ? interpolate(f, [0, 4], [0.25, 1], clamp) : 1;
  return <AbsoluteFill style={{opacity: op}}>{children}</AbsoluteFill>;
};


// Trọng 12/12 (Tóm tắt Nvidia trong 10 phút): thanh mốc năm mỏng ở mép trên, sáng dần năm đang kể,
// để người xem biết mình đang ở đâu trong cả câu chuyện. Chỉ vẽ khi kịch bản ghi "timeline".
const TimelineBar: React.FC<{tl: {years: number[]; marks: {t: number; year: number}[]}; W: number}> = ({tl, W}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sec = f / fps;
  const ys = tl.years;
  if (!ys.length || !tl.marks.length || sec < tl.marks[0].t) return null;
  const done = tl.marks.filter((m) => m.t <= sec);
  const cur = done[done.length - 1];
  const ci = Math.max(0, ys.indexOf(cur.year));
  const pi = done.length > 1 ? Math.max(0, ys.indexOf(done[done.length - 2].year)) : ci;
  const k = ease((sec - cur.t) / 0.7);
  const pos = pi + (ci - pi) * k;
  const fadeIn = ease((sec - tl.marks[0].t) / 0.6);
  const padX = WIDE ? 90 : 60;
  const top = WIDE ? 22 : 70;
  const span = W - padX * 2;
  const x = (i: number) => padX + (ys.length > 1 ? (span * i) / (ys.length - 1) : span / 2);
  return (
    <div style={{position: 'absolute', left: 0, top, width: W, height: 56, zIndex: 30, opacity: 0.95 * fadeIn, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: padX, top: 13, width: span, height: 4, borderRadius: 2, background: 'rgba(28,26,46,0.18)'}} />
      <div style={{position: 'absolute', left: padX, top: 13, width: x(pos) - padX, height: 4, borderRadius: 2, background: GOLD,
        boxShadow: '0 0 10px rgba(255,201,60,0.7)'}} />
      {ys.map((y, i) => {
        const on = i <= pos + 0.001;
        const isCur = i === ci;
        const pulse = isCur ? 1 + 0.25 * Math.max(0, 1 - (sec - cur.t) / 0.5) : 1;
        return (
          <div key={y} style={{position: 'absolute', left: x(i), top: 0, transform: 'translateX(-50%)', textAlign: 'center'}}>
            <div style={{width: isCur ? 22 : 14, height: isCur ? 22 : 14, margin: `${isCur ? 4 : 8}px auto 0`, borderRadius: '50%',
              background: on ? GOLD : PAPER, border: `3px solid ${INK}`, transform: `scale(${pulse})`}} />
            <div style={{marginTop: 4, fontFamily: FONT, fontWeight: isCur ? 900 : 700,
              fontSize: isCur ? (WIDE ? 24 : 30) : (WIDE ? 17 : 22), color: INK, opacity: on ? 1 : 0.45,
              textShadow: '0 1px 0 rgba(255,255,255,0.8)'}}>{y}</div>
          </div>
        );
      })}
    </div>
  );
};

export const Story: React.FC<StoryProps> = (p) => {
  useFonts();
  const {width: W, height: H} = useVideoConfig();
  WIDE = W > H;
  SAFE_R = WIDE ? 60 : 130;
  SAFE_B = WIDE ? 110 : 380;
  LABEL_STYLE = p.labelStyle === 'sticker' ? 'sticker' : 'clean';
  MOTION3D = p.motion === '3d';
  return (
    <AbsoluteFill style={{background: PAPER}}>
      {p.shots.map((s, i) => (
        <Sequence key={i} from={Math.round(s.start * p.fps)} durationInFrames={Math.max(1, Math.round(s.dur * p.fps))}>
          <ShotFade active={i > 0} dir={i % 2 ? 1 : -1}>
            {s.kind === 'board' ? <Board s={s} W={W} H={H} />
              : s.kind === 'split' ? <Split s={s} W={W} H={H} />
              : s.kind === 'subscribe' ? <Subscribe s={s} W={W} H={H} />
              : <SceneView s={s} W={W} H={H} dur={s.dur} isHook={s.start < 15} />}
          </ShotFade>
        </Sequence>
      ))}
      {(p.cameos ?? []).map((c, i) => (
        <Sequence key={'c' + i} from={Math.round(c.t * p.fps)} durationInFrames={Math.max(1, Math.round(c.dur * p.fps))}>
          <CameoView c={c} W={W} H={H} />
        </Sequence>
      ))}
      {(p.logos ?? []).map((lg, i) => (
        <Sequence key={'l' + i} from={Math.round(lg.t * p.fps)} durationInFrames={Math.max(1, Math.round(lg.dur * p.fps))}>
          <LogoView lg={lg} />
        </Sequence>
      ))}
      {p.timeline ? <TimelineBar tl={p.timeline} W={W} /> : null}
      {p.brandIntro ? (   // Trọng 12/12: intro avatar phù thuỷ ("Bản mới") phát chồng lên câu chào kênh, có tiếng ting riêng
        <Sequence from={Math.round(p.brandIntro.t * p.fps)} durationInFrames={Math.max(1, Math.round(p.brandIntro.dur * p.fps))}>
          <AbsoluteFill style={{zIndex: 60}}>
            <OffthreadVideo src={staticFile(p.brandIntro.src)} volume={0.75} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </AbsoluteFill>
        </Sequence>
      ) : null}
      {p.audio ? <Audio src={staticFile(p.audio)} /> : null}
      {p.sfx ? <Audio src={staticFile(p.sfx)} volume={0.5} /> : null}
    </AbsoluteFill>
  );
};
