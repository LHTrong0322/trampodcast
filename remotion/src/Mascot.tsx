import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, Word} from './ui';

// Trọng 02/12: MC penguin của kênh. Ảnh tĩnh (thư viện tư thế ở assets/mascot), chuyển động bằng code:
// nhảy vào khung đầu cảnh, thở nhẹ, nhún theo nhịp nói, mỗi cảm xúc một kiểu (vui nảy, buồn cúi, sốc rung, nghĩ nghiêng đầu).
export type MascotInfo = {src: string; mood: string; facing?: 'left' | 'right'};

// Video insight cũ: smooth = false, giữ nguyên chuyển động như trước.
// Trọng 03/12 (khuôn đối thoại, smooth = true): mọi chuyển động là sóng mượt, không bật giật theo từng chữ.
//   offset: số khung từ đầu video tới đầu cảnh, để nhịp thở, nhịp lắc liền mạch qua các cảnh (không nhảy cóc khi đổi câu).
//   prev: ảnh tư thế ở câu trước, mờ dần sang tư thế mới thay vì đổi cái rụp.
//   listen: đang nghe người khác nói (gật gù chậm). enterAnim: false = đã đứng sẵn trong khung từ câu trước.
export const Mascot: React.FC<{m: MascotInfo; words?: Word[]; size: number; style: React.CSSProperties; face?: 'left' | 'right'; still?: boolean;
  smooth?: boolean; listen?: boolean; enterAnim?: boolean; offset?: number; prev?: string}> = (p) => {
  if (p.smooth && !p.still) {
    return <SmoothMascot {...p} />;
  }
  return <ClassicMascot {...p} />;
};

const SmoothMascot: React.FC<{m: MascotInfo; words?: Word[]; size: number; style: React.CSSProperties; face?: 'left' | 'right';
  listen?: boolean; enterAnim?: boolean; offset?: number; prev?: string}> = ({
  m, words = [], size, style, face = 'right', listen = false, enterAnim = true, offset = 0, prev,
}) => {
  const lf = useCurrentFrame();            // khung trong cảnh
  const {fps} = useVideoConfig();
  const t = lf / fps;
  const g = (lf + offset) / fps;           // giờ chung cả video
  const mood = m.mood || 'neutral';
  // vào khung: trượt lên êm, không nảy
  const enter = enterAnim ? spring({frame: lf, fps, config: {damping: 20, stiffness: 110}}) : 1;
  // đang nói: bật lên mượt ở chữ đầu, tắt mượt sau chữ cuối
  const w0 = words.length ? words[0].s : 99;
  const w1 = words.length ? words[words.length - 1].e : -1;
  const speaking = words.length ? interpolate(t, [w0 - 0.15, w0 + 0.25, w1, w1 + 0.4], [0, 1, 1, 0], clamp) : 0;
  // nhịp nói: sóng sin khoảng 2,4 lần mỗi giây (gần nhịp âm tiết), biên độ theo "speaking" nên không có cú bật nào
  const wave = 0.5 - 0.5 * Math.cos(2 * Math.PI * 2.4 * t);
  const talk = speaking * wave;
  const lean = speaking * (face === 'right' ? 1 : -1) * 3;
  const sway = Math.sin(2 * Math.PI * g / 3.1) * 1.4;                         // lắc nhẹ liên tục
  const breathe = Math.sin(2 * Math.PI * g / 2.6);                             // thở
  const nod = listen ? Math.sin(2 * Math.PI * g / 1.9) * 1.6 : 0;             // người nghe gật gù
  const moodTilt = mood === 'think' ? 5 : ['sad', 'chart_down', 'rekt', 'cry'].includes(mood) ? -3 : 0;
  const flip = (m.facing || 'left') !== face ? -1 : 1;
  const sy = 1 + breathe * 0.01 + talk * 0.045;
  const sx = 1 - breathe * 0.005 - talk * 0.012;
  const lift = -talk * size * 0.025;
  // đổi tư thế: tư thế cũ mờ đi, tư thế mới hiện ra trong 0,25 giây, kèm nhún nhẹ một nhịp
  const mix = prev && prev !== m.src ? interpolate(lf, [0, 6], [0, 1], clamp) : 1;
  const morph = prev && prev !== m.src ? Math.sin(mix * Math.PI) * 0.03 : 0;
  const img = (src: string, o: number) => (
    <Img src={staticFile(src)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'contain',
      objectPosition: 'bottom', opacity: o, transform: `scale(${(sx - morph * 0.5) * flip}, ${sy + morph})`, transformOrigin: '50% 100%',
      filter: 'drop-shadow(0 10px 18px rgba(20,24,51,0.18))'}} />
  );
  return (
    <div style={{position: 'absolute', width: size, height: size, ...style, pointerEvents: 'none',
      transform: `translateY(${(1 - enter) * size * 0.35 + lift}px) rotate(${moodTilt + lean + sway + nod}deg)`,
      transformOrigin: '50% 100%', opacity: interpolate(enter, [0, 0.4], [0, 1], clamp)}}>
      {mix < 1 && prev ? img(prev, 1) : null}   {/* ảnh cũ giữ đậm, ảnh mới hiện dần đè lên: không bị nhìn xuyên */}
      {img(m.src, mix)}
    </div>
  );
};

const ClassicMascot: React.FC<{m: MascotInfo; words?: Word[]; size: number; style: React.CSSProperties; face?: 'left' | 'right'; still?: boolean}> = ({
  m, words = [], size, style, face = 'right', still = false,
}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const enter = still ? 1 : spring({frame: f, fps, config: {damping: 11, stiffness: 140}});
  const mood = m.mood || 'neutral';
  // nhún khi bắt đầu mỗi chữ (giọng nói), tắt dần trong 0,15 giây
  const last = still ? undefined : [...words].reverse().find((w) => w.s <= t);
  const talk = last ? Math.max(0, 1 - (t - last.s) / 0.15) : 0;
  const breathe = still ? 0 : Math.sin(f / 14);
  const bob = still ? 0 : Math.sin(f / 19) * (mood === 'sad' || mood === 'chart_down' || mood === 'rekt' ? 2 : 5);
  const happy = ['happy', 'celebrate', 'moon', 'chart_up', 'coin', 'money'].includes(mood);
  const hop = still ? 0 : happy ? Math.abs(Math.sin(f / 9)) * -10 * interpolate(t, [0, 2.2], [1, 0.25], clamp) : 0;
  const shake = !still && ['shock', 'warn'].includes(mood) ? Math.sin(f * 2.2) * interpolate(t, [0, 0.6], [6, 0], clamp) : 0;
  const tilt = still ? 0 : (mood === 'think' ? 5 + Math.sin(f / 22) * 2 : mood === 'sad' || mood === 'chart_down' ? -4 : Math.sin(f / 31) * 1.2);
  const flip = (m.facing || 'left') !== face ? -1 : 1;
  const sy = 1 + breathe * 0.012 + talk * 0.025;
  const sx = 1 - breathe * 0.006 + talk * 0.01;
  return (
    <div style={{position: 'absolute', width: size, height: size, ...style, pointerEvents: 'none',
      transform: `translate(${shake}px, ${(1 - enter) * size * 0.6 + bob + hop}px) rotate(${tilt}deg)`, transformOrigin: '50% 100%',
      opacity: interpolate(enter, [0, 0.25], [0, 1], clamp)}}>
      <Img src={staticFile(m.src)} style={{width: '100%', height: '100%', objectFit: 'contain', objectPosition: 'bottom',
        transform: `scale(${sx * flip}, ${sy})`, transformOrigin: '50% 100%',
        filter: 'drop-shadow(0 10px 18px rgba(20,24,51,0.18))'}} />
    </div>
  );
};
