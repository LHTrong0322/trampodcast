import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, CountUp, FONT} from './ui';

// Trọng 03/12: "video có thêm nhiều cảnh liên quan đến text". Cảnh chèn bật ra đúng lúc nói tới từ khoá, rồi về lại nhân vật.
// Hai loại: tranh minh hoạ (Codex vẽ, assets/cast/insert/) và thẻ số liệu vẽ bằng code (số luôn đúng như kịch bản).
// Phụ đề nằm ngoài cảnh chèn (Dialogue vẽ Bubble sau cùng) nên lời thoại vẫn chạy tiếp.
export type ChartItem = {label: string; value?: number; display?: string; text?: string};
export type Insert = {
  t: number; dur: number;
  kind: 'img' | 'timeline' | 'bars' | 'stats';
  src?: string; title?: string; items?: ChartItem[];
};

const INK = '#141833';
const GOLD = '#FFD23F';
const SAFE_R = 140;   // mép phải bị nút của app che

// vào: hiện nhanh từ dưới + phóng nhẹ; ra: mờ nhanh 6 khung cuối
const useInOut = (dur: number) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame: f, fps, config: {damping: 15, stiffness: 190}});
  const out = interpolate(f, [dur * fps - 6, dur * fps], [1, 0], clamp);
  return {f, fps, enter, op: Math.min(enter * 1.4, 1) * out};
};

const Title: React.FC<{text?: string; f: number}> = ({text, f}) => text ? (
  <div style={{position: 'absolute', top: 240, left: 50, right: SAFE_R + 10, display: 'flex', justifyContent: 'center'}}>
    <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 76, lineHeight: 1.08, color: INK, background: GOLD, textAlign: 'center',
      padding: '14px 30px', borderRadius: 24, border: `5px solid ${INK}`, boxShadow: `0 10px 0 rgba(20,24,51,0.85)`,
      transform: `rotate(-2deg) scale(${interpolate(f, [2, 10], [0.6, 1], clamp)})`}}>{text}</div>
  </div>
) : null;

// Tranh minh hoạ: lấp kín khung, đẩy chậm vào (Ken Burns), viền tối nhẹ cho chữ nổi
const Picture: React.FC<{ins: Insert}> = ({ins}) => {
  const {f, fps, op} = useInOut(ins.dur);
  const z = 1.06 + 0.08 * (f / (ins.dur * fps));
  return (
    <AbsoluteFill style={{opacity: op, background: INK}}>
      <Img src={staticFile(ins.src!)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(20,24,51,0.35) 0%, rgba(20,24,51,0) 30%, rgba(20,24,51,0) 60%, rgba(20,24,51,0.45) 100%)'}} />
      <Title text={ins.title} f={f} />
    </AbsoluteFill>
  );
};

const Card: React.FC<{children: React.ReactNode; title?: string; ins: Insert}> = ({children, title, ins}) => {
  const {f, enter, op} = useInOut(ins.dur);
  return (
    <AbsoluteFill style={{opacity: op}}>
      <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 35%, #26306A 0%, #141833 75%)'}} />
      <Title text={title} f={f} />
      <div style={{position: 'absolute', top: 400, left: 60, right: SAFE_R + 20, bottom: 720,
        transform: `translateY(${(1 - enter) * 60}px)`}}>{children}</div>
    </AbsoluteFill>
  );
};

// Dòng thời gian: các mốc hiện lần lượt, đường nối chạy theo
const Timeline: React.FC<{ins: Insert}> = ({ins}) => {
  const f = useCurrentFrame();
  const items = ins.items || [];
  const n = Math.max(1, items.length);
  const step = Math.max(5, Math.min(12, (ins.dur * 30 - 20) / n));
  const prog = interpolate(f, [4, 4 + step * (n - 0.5)], [0, 1], clamp);
  return (
    <Card ins={ins} title={ins.title}>
      <div style={{position: 'absolute', left: 70, top: 20, bottom: 20, width: 10, borderRadius: 5, background: 'rgba(255,255,255,0.18)'}} />
      <div style={{position: 'absolute', left: 70, top: 20, height: `${prog * 100}%`, maxHeight: 'calc(100% - 40px)', width: 10,
        borderRadius: 5, background: GOLD}} />
      {items.map((it, i) => {
        const a = interpolate(f, [4 + i * step, 10 + i * step], [0, 1], clamp);
        return (
          <div key={i} style={{position: 'absolute', left: 0, right: 0, top: `${(i + 0.5) / n * 100}%`, transform: `translate(${(1 - a) * 40}px, -50%)`,
            opacity: a, display: 'flex', alignItems: 'center', gap: 34}}>
            <div style={{marginLeft: 51, width: 48, height: 48, borderRadius: 24, background: GOLD, border: `6px solid ${INK}`, flex: 'none'}} />
            <div>
              <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 70, color: GOLD, lineHeight: 1}}>{it.label}</div>
              {it.text ? <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 44, color: '#fff', lineHeight: 1.15, marginTop: 6}}>{it.text}</div> : null}
            </div>
          </div>
        );
      })}
    </Card>
  );
};

// Cột so sánh: cột mọc lên theo giá trị, cột lớn nhất màu vàng
const Bars: React.FC<{ins: Insert}> = ({ins}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const items = ins.items || [];
  const max = Math.max(1e-9, ...items.map((i) => i.value || 0));
  return (
    <Card ins={ins} title={ins.title}>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'flex-end', justifyContent: 'space-around', gap: 30}}>
        {items.map((it, i) => {
          const g = spring({frame: f - 5 - i * 6, fps, config: {damping: 16, stiffness: 120}});
          const h = Math.max(0.04, (it.value || 0) / max);
          const top = (it.value || 0) === max;
          return (
            <div key={i} style={{flex: 1, height: '100%', display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', alignItems: 'center'}}>
              <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 96, color: top ? GOLD : '#fff', opacity: g, marginBottom: 10, lineHeight: 1}}>
                {it.display ?? it.value}</div>
              <div style={{width: '100%', height: `${h * g * 66}%`, background: top ? GOLD : '#5B8DEF', borderRadius: '22px 22px 0 0',
                border: `5px solid ${INK}`}} />
              <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 54, color: '#fff', marginTop: 16, textAlign: 'center', lineHeight: 1.1}}>
                {it.label}</div>
            </div>
          );
        })}
      </div>
    </Card>
  );
};

// Thẻ số: 1 đến 3 con số lớn bật lần lượt
const Stats: React.FC<{ins: Insert}> = ({ins}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const items = (ins.items || []).slice(0, 3);
  return (
    <Card ins={ins} title={ins.title}>
      <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 34}}>
        {items.map((it, i) => {
          const g = spring({frame: f - 4 - i * 7, fps, config: {damping: 13, stiffness: 170}});
          return (
            <div key={i} style={{background: '#fff', borderRadius: 30, border: `5px solid ${INK}`, boxShadow: '0 10px 0 rgba(0,0,0,0.45)',
              padding: '18px 30px', transform: `scale(${0.7 + 0.3 * g})`, opacity: g, textAlign: 'center'}}>
              <CountUp value={it.display ?? String(it.value ?? '')} size={items.length > 2 ? 96 : 120} color={INK} />
              <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 42, color: '#3A4170', marginTop: 4}}>{it.label}</div>
            </div>
          );
        })}
      </div>
    </Card>
  );
};

export const InsertView: React.FC<{ins: Insert}> = ({ins}) =>
  ins.kind === 'img' && ins.src ? <Picture ins={ins} />
    : ins.kind === 'timeline' ? <Timeline ins={ins} />
    : ins.kind === 'bars' ? <Bars ins={ins} />
    : ins.kind === 'stats' ? <Stats ins={ins} />
    : null;
