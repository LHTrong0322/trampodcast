import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, Word} from './ui';

// Trọng 02/12: MC penguin của kênh. Ảnh tĩnh (thư viện tư thế ở assets/mascot), chuyển động bằng code:
// nhảy vào khung đầu cảnh, thở nhẹ, nhún theo nhịp nói, mỗi cảm xúc một kiểu (vui nảy, buồn cúi, sốc rung, nghĩ nghiêng đầu).
export type MascotInfo = {src: string; mood: string; facing?: 'left' | 'right'};

// energy: độ mạnh cử động khi nói (1 = như video insight cũ). listen: đang nghe người khác nói (gật gù, phản ứng nhẹ).
// Trọng 03/12: khuôn đối thoại dùng energy cao để nhân vật trông "đang sống", không như ảnh dán.
export const Mascot: React.FC<{m: MascotInfo; words?: Word[]; size: number; style: React.CSSProperties; face?: 'left' | 'right'; still?: boolean;
  energy?: number; listen?: boolean; enterAnim?: boolean}> = ({
  m, words = [], size, style, face = 'right', still = false, energy = 1, listen = false, enterAnim = true,
}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const enter = still || !enterAnim ? 1 : spring({frame: f, fps, config: {damping: 11, stiffness: 140}});
  const mood = m.mood || 'neutral';
  // nhún khi bắt đầu mỗi chữ (giọng nói), tắt dần trong 0,15 giây
  const last = still ? undefined : [...words].reverse().find((w) => w.s <= t);
  const talk = last ? Math.max(0, 1 - (t - last.s) / 0.15) : 0;
  // đang trong câu nói (bật mượt từ chữ đầu, tắt mượt sau chữ cuối): người nói nghiêng về phía người nghe
  const w0 = words.length ? words[0].s : 99;
  const w1 = words.length ? words[words.length - 1].e : -1;
  const speaking = still || !words.length ? 0 : interpolate(t, [w0 - 0.1, w0 + 0.15, w1, w1 + 0.3], [0, 1, 1, 0], clamp);
  const lean = speaking * (face === 'right' ? 1 : -1) * 2.5 * Math.min(energy, 2);
  // người nghe: gật gù chậm + giật mình nhẹ lúc người kia bắt đầu nói
  const nod = !still && listen ? Math.max(0, Math.sin(f / 11)) ** 3 * 3 : 0;
  const startle = !still && listen ? spring({frame: f - 8, fps, config: {damping: 9, stiffness: 220}}) : 1;
  const react = listen ? Math.sin(startle * Math.PI) * -size * 0.03 : 0;   // nảy lên 1 lần rồi về chỗ
  const breathe = still ? 0 : Math.sin(f / 14);
  const bob = still ? 0 : Math.sin(f / 19) * (mood === 'sad' || mood === 'chart_down' || mood === 'rekt' ? 2 : 5);
  const happy = ['happy', 'celebrate', 'moon', 'chart_up', 'coin', 'money'].includes(mood);
  const hop = still ? 0 : happy ? Math.abs(Math.sin(f / 9)) * -10 * interpolate(t, [0, 2.2], [1, 0.25], clamp) : 0;
  const shake = !still && ['shock', 'warn'].includes(mood) ? Math.sin(f * 2.2) * interpolate(t, [0, 0.6], [6, 0], clamp) : 0;
  const tilt = still ? 0 : (mood === 'think' ? 5 + Math.sin(f / 22) * 2 : mood === 'sad' || mood === 'chart_down' ? -4 : Math.sin(f / 31) * 1.2);
  const flip = (m.facing || 'left') !== face ? -1 : 1;
  const sy = 1 + breathe * 0.012 + talk * 0.025 * energy;
  const sx = 1 - breathe * 0.006 + talk * 0.01 * energy;
  const lift = energy > 1 ? -talk * size * 0.018 * (energy - 1) : 0;
  return (
    <div style={{position: 'absolute', width: size, height: size, ...style, pointerEvents: 'none',
      transform: `translate(${shake}px, ${(1 - enter) * size * 0.6 + bob + hop + lift + react}px) rotate(${tilt + lean + nod}deg)`,
      transformOrigin: '50% 100%',
      opacity: interpolate(enter, [0, 0.25], [0, 1], clamp)}}>
      <Img src={staticFile(m.src)} style={{width: '100%', height: '100%', objectFit: 'contain', objectPosition: 'bottom',
        transform: `scale(${sx * flip}, ${sy})`, transformOrigin: '50% 100%',
        filter: 'drop-shadow(0 10px 18px rgba(20,24,51,0.18))'}} />
    </div>
  );
};
