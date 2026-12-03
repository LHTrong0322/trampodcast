import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, clamp, CountUp, FONT, useFonts, Word} from './ui';
import {Mascot, PoseKey} from './Mascot';
import {Insert, InsertView} from './Inserts';

// Trọng 03/12: khuôn video đối thoại (docs/khuon-video-doi-thoai.md). Nhân vật penguin đứng trên nền minh hoạ,
// thoại hiện thành bong bóng có tên người nói. Tối đa 5 kiểu cảnh: skit | teach | bignum | versus | end.
// Vùng an toàn 9:16: trên 220, dưới 420, phải 140 điểm ảnh bị giao diện app che.
export type Actor = {id: string; name: string; src: string; facing?: 'left' | 'right'; mood?: string; label?: string; prev?: string;
  talk?: number[]; mouth?: string; blink?: string; poses?: PoseKey[]};
export type Shot = {t: number; shot: 'wide' | 'medium' | 'close' | 'punch'};
export type DScene = {
  scene: 'skit' | 'teach' | 'bignum' | 'versus' | 'end';
  start: number; dur: number; text: string; words?: Word[];
  speaker: Actor; others?: Actor[]; bg?: string;
  value?: string; label?: string; caption?: string;
  left?: Actor; right?: Actor;
  cont?: boolean; speakerRight?: boolean; shots?: Shot[];   // cảnh nối tiếp cùng nền: không nhảy vào lại, giữ chỗ đứng
  inserts?: Insert[];   // cảnh chèn tại từ khoá (Inserts.tsx)
};
export type DialogueProps = {fps: number; width: number; height: number; duration: number; audio?: string;
  music?: string; scenes: DScene[]; brand?: {name?: string}; title?: string};

const COLORS: Record<string, string> = {penguin: '#2F7DE1', fomo: '#E5484D', buffett: '#1F2A44'};
const col = (id: string) => COLORS[id] || '#4F5BD5';

const Bubble: React.FC<{sc: DScene}> = ({sc}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const pop = spring({frame: f, fps, config: {damping: 13, stiffness: 170}});
  const words = sc.words && sc.words.length ? sc.words : null;
  return (
    <div style={{position: 'absolute', left: 60, right: 160, bottom: 430, transform: `scale(${0.85 + 0.15 * pop})`,
      transformOrigin: '20% 100%', opacity: pop}}>
      {sc.speaker.name ? <div style={{display: 'inline-block', background: col(sc.speaker.id), color: '#fff', fontFamily: FONT, fontWeight: 800,
        fontSize: 34, padding: '8px 22px', borderRadius: 16, marginBottom: -6, marginLeft: 18, position: 'relative', zIndex: 2}}>
        {sc.speaker.name}
      </div> : null}
      <div style={{background: '#fff', border: `5px solid ${C.ink || '#141833'}`, borderRadius: 30, padding: '26px 32px',
        boxShadow: '0 12px 0 rgba(20,24,51,0.85)', fontFamily: FONT, fontWeight: 700, fontSize: 52, lineHeight: 1.28,
        color: '#141833'}}>
        {words ? words.map((w, i) => (
          <span key={i} style={{opacity: t >= w.s - 0.05 ? 1 : 0.28}}>{w.t} </span>
        )) : sc.text}
      </div>
    </div>
  );
};

const Stage: React.FC<{bg?: string; tint?: string}> = ({bg, tint}) => (
  <AbsoluteFill style={{background: tint || '#DDE7FA'}}>
    {bg ? <Img src={staticFile(bg)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
  </AbsoluteFill>
);

const Who: React.FC<{a: Actor; sc: DScene; talking: boolean; words?: Word[]; size: number; x: number; bottom: number; face: 'left' | 'right'}> = ({
  a, sc, talking, words, size, x, bottom, face,
}) => {
  const {fps} = useVideoConfig();
  return (
    <Mascot m={{src: a.src, mood: a.mood || 'neutral', facing: a.facing || 'left'}} words={talking ? words : []} size={size}
      face={face} smooth listen={!talking} enterAnim={!sc.cont} offset={Math.round(sc.start * fps)} prev={a.prev}
      talk={talking ? a.talk : []} mouthSrc={a.mouth} blinkSrc={a.blink} poses={talking ? a.poses : []}
      style={{left: x, bottom}} />
  );
};

// Máy quay (Trọng 03/12): cảnh được cắt toàn / trung / cận theo danh sách cú máy, trong mỗi cú đẩy chậm vào.
// Cắt là cắt thẳng (như phim), không phóng to từ từ. Phụ đề nằm NGOÀI máy quay nên không bị phóng theo.
const ZOOM: Record<string, number> = {wide: 1, medium: 1.16, close: 1.42, punch: 1.12};
const focusOf = (sc: DScene, W: number, H: number, shot: string): [number, number] => {
  const other = (sc.others || [])[0];
  if (sc.scene === 'skit') {
    const size = other ? 640 : 760;
    const x = !other ? (W - size) / 2 : sc.speakerRight ? W - size - 70 : 20;
    return [x + size / 2, H - 740 - size * 0.62];
  }
  if (sc.scene === 'teach') return [W / 2, H - 740 - 720 * 0.62];
  if (sc.scene === 'bignum') return shot === 'punch' ? [W / 2 - 50, 460] : [30 + 260, H - 760 - 520 * 0.62];
  return [W / 2 - 70, H * 0.45];
};
const Cam: React.FC<{sc: DScene; W: number; H: number; children: React.ReactNode}> = ({sc, W, H, children}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const shots = sc.shots && sc.shots.length ? sc.shots : [{t: 0, shot: 'wide' as const}];
  let i = 0;
  while (i + 1 < shots.length && shots[i + 1].t <= t) i++;
  const s0 = shots[i];
  const s1 = i + 1 < shots.length ? shots[i + 1].t : sc.dur;
  const push = interpolate(t, [s0.t, s1], [0, 1], clamp);
  const z = (ZOOM[s0.shot] || 1) * (1 + 0.04 * push);
  const [fx, fy] = focusOf(sc, W, H, s0.shot);
  const cx = W / 2 - 70, cy = H * 0.4;   // đưa điểm nhìn về giữa phần trên khung (phần dưới để phụ đề)
  const tx = Math.min(0, Math.max(W - z * W, cx - z * fx));
  const ty = Math.min(0, Math.max(H - z * H, cy - z * fy));
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translate(${tx}px, ${ty}px) scale(${z})`, transformOrigin: '0 0'}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

const Skit: React.FC<{sc: DScene; W: number}> = ({sc, W}) => {
  const other = (sc.others || [])[0];
  const size = other ? 640 : 760;
  return (
    <>
      <Stage bg={sc.bg} />
      {other ? <Who a={other} sc={sc} talking={false} size={size * 0.92} bottom={760}
        x={sc.speakerRight ? 20 : W - size * 0.92 - 70} face={sc.speakerRight ? 'right' : 'left'} /> : null}
      <Who a={sc.speaker} sc={sc} talking words={sc.words} size={size} bottom={740}
        x={!other ? (W - size) / 2 : sc.speakerRight ? W - size - 70 : 20} face={sc.speakerRight ? 'left' : 'right'} />
    </>
  );
};

// nhãn bài học nằm NGOÀI máy quay (như phụ đề): cú cận không cắt mất chữ (lỗi thấy ở bản Buffett 03/12)
const TeachLabel: React.FC<{sc: DScene}> = ({sc}) => sc.label ? (
  <div style={{position: 'absolute', top: 250, left: 60, right: 160, display: 'flex', justifyContent: 'center'}}>
    <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 64, lineHeight: 1.1, color: '#141833', textAlign: 'center',
      background: '#FFD23F', borderRadius: 26, padding: '16px 30px', border: '5px solid #141833',
      boxShadow: '0 10px 0 rgba(20,24,51,0.85)'}}>{sc.label}</div>
  </div>
) : null;

const Teach: React.FC<{sc: DScene; W: number}> = ({sc, W}) => (
  <>
    <Stage bg={sc.bg} />
    <Who a={sc.speaker} sc={sc} talking words={sc.words} size={720} x={(W - 720) / 2} bottom={740} face="right" />
  </>
);

const BigNum: React.FC<{sc: DScene; W: number}> = ({sc, W}) => {
  const react = (sc.others || [])[0];
  return (
    <>
      <Stage bg={sc.bg} tint="#141833" />
      <AbsoluteFill style={{background: 'rgba(20,24,51,0.55)'}} />
      <div style={{position: 'absolute', top: 330, left: 40, right: 140, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <CountUp value={sc.value || ''} size={(sc.value || '').length > 9 ? 118 : (sc.value || '').length > 6 ? 150 : 190} color="#FFD23F" />
        {sc.label ? <div style={{marginTop: 18, fontFamily: FONT, fontWeight: 800, fontSize: 54, color: '#fff', textAlign: 'center'}}>
          {sc.label}</div> : null}
      </div>
      <Who a={sc.speaker} sc={sc} talking words={sc.words} size={520} x={30} bottom={760} face="right" />
      {react ? <Who a={react} sc={sc} talking={false} size={520} x={W - 520 - 120} bottom={760} face="left" /> : null}
    </>
  );
};

const Versus: React.FC<{sc: DScene; W: number; H: number}> = ({sc, W, H}) => {
  const f = useCurrentFrame();
  const half = (W - 140) / 2;
  const side = (a: Actor | undefined, x: number, tint: string, face: 'left' | 'right') => a ? (
    <div style={{position: 'absolute', left: x, top: 0, width: half, height: H, background: tint, overflow: 'hidden'}}>
      <div style={{position: 'absolute', top: 290, left: 24, right: 24, textAlign: 'center', fontFamily: FONT, fontWeight: 900,
        fontSize: 48, color: '#141833', lineHeight: 1.15, background: 'rgba(255,255,255,0.92)', borderRadius: 28,
        padding: '18px 14px', boxShadow: '0 8px 0 rgba(20,24,51,0.25)'}}>{a.label}</div>
      <Who a={a} sc={sc} talking={a.id === sc.speaker.id} words={sc.words} size={half + 40} x={-20} bottom={720} face={face} />
    </div>
  ) : null;
  return (
    <>
      <Stage bg={sc.bg} />
      {side(sc.left, 0, 'rgba(229,72,77,0.18)', 'right')}
      {side(sc.right, half, 'rgba(47,125,225,0.18)', 'left')}
      <div style={{position: 'absolute', left: half - 70, top: 900, width: 140, height: 140, borderRadius: 70, background: '#141833',
        color: '#FFD23F', fontFamily: FONT, fontWeight: 900, fontSize: 60, display: 'grid', placeItems: 'center',
        transform: `scale(${interpolate(f, [0, 8], [0.4, 1], clamp)})`}}>VS</div>
    </>
  );
};

const End: React.FC<{sc: DScene; W: number; brand?: string}> = ({sc, W, brand}) => (
  <>
    <Stage bg={sc.bg} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(20,24,51,0.0) 40%, rgba(20,24,51,0.35) 100%)'}} />
    {/* Trọng 03/12: 3 nhân vật xếp hàng ngang, người nói ở giữa và đứng trước, không che người khác */}
    {(sc.others || []).map((o, i) => (
      <Who key={i} a={o} sc={sc} talking={false} size={400} x={i % 2 ? W - 140 - 390 : -20} bottom={800} face={i % 2 ? 'left' : 'right'} />
    ))}
    <Who a={sc.speaker} sc={sc} talking words={sc.words} size={(sc.others || []).length > 1 ? 480 : 600}
      x={(W - 140 - ((sc.others || []).length > 1 ? 480 : 600)) / 2 + ((sc.others || []).length === 1 ? 140 : 0)} bottom={720} face="right" />
    {sc.caption ? <div style={{position: 'absolute', top: 290, left: 60, right: 160, textAlign: 'center', fontFamily: FONT,
      fontWeight: 900, fontSize: 84, color: '#fff', textShadow: '0 6px 0 rgba(20,24,51,0.9)'}}>{sc.caption}</div> : null}
    {brand ? <div style={{position: 'absolute', bottom: 330, left: 0, right: 140, textAlign: 'center', fontFamily: FONT,
      fontWeight: 800, fontSize: 36, color: '#fff'}}>{brand}</div> : null}
  </>
);

export const Dialogue: React.FC<DialogueProps> = (p) => {
  useFonts();
  const {width: W, height: H} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: '#DDE7FA'}}>
      {p.scenes.map((sc, i) => (
        <Sequence key={i} from={Math.round(sc.start * p.fps)} durationInFrames={Math.max(1, Math.round(sc.dur * p.fps))}>
          <Cam sc={sc} W={W} H={H}>
            {sc.scene === 'teach' ? <Teach sc={sc} W={W} />
              : sc.scene === 'bignum' ? <BigNum sc={sc} W={W} />
              : sc.scene === 'versus' ? <Versus sc={sc} W={W} H={H} />
              : sc.scene === 'end' ? <End sc={sc} W={W} brand={p.brand?.name} />
              : <Skit sc={sc} W={W} />}
          </Cam>
          {sc.scene === 'teach' ? <TeachLabel sc={sc} /> : null}
          {(sc.inserts || []).map((ins, k) => (
            <Sequence key={k} from={Math.round(ins.t * p.fps)} durationInFrames={Math.max(1, Math.round(ins.dur * p.fps))}>
              <InsertView ins={ins} />
            </Sequence>
          ))}
          <Bubble sc={sc} />
        </Sequence>
      ))}
      {p.audio ? <Audio src={staticFile(p.audio)} /> : null}
      {p.music ? <Audio src={staticFile(p.music)} volume={0.12} /> : null}
    </AbsoluteFill>
  );
};
