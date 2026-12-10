import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

export type BoardItem = {
  badge: string;
  title: string;
  sub: string;
  highlight?: boolean;
};

export type LongShot = {
  id: string;
  kind: 'clip' | 'board';
  chapter?: string;
  start: number;
  dur: number;
  image?: string;
  video?: string;
  zoom?: 'in' | 'out' | 'none';
  title?: string;
  accent?: string;
  items?: BoardItem[];
  subtitle?: string;
};

export type LongStoryboardProps = {
  title: string;
  fps: number;
  width: number;
  height: number;
  audio?: string;
  duration: number;
  shots: LongShot[];
};

const FONT = 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
const PAPER = '#FBF8F1';
const INK = '#181A2A';
const GOLD = '#FFC93C';

const ChapterPill: React.FC<{label?: string}> = ({label}) => {
  if (!label) return null;
  return (
    <div
      style={{
        position: 'absolute',
        top: 24,
        left: 28,
        zIndex: 10,
        background: 'rgba(20, 24, 42, 0.76)',
        color: '#FFFFFF',
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: 18,
        padding: '8px 18px',
        borderRadius: 999,
        border: '1.5px solid rgba(255, 255, 255, 0.22)',
        letterSpacing: '0.02em',
        boxShadow: '0 6px 18px rgba(0, 0, 0, 0.24)',
      }}
    >
      {label}
    </div>
  );
};

// Canh tranh toan man hinh 16:9 dung vibe video dau tien (khong sub cung, day may quay muot)
const ClipShot: React.FC<{shot: LongShot}> = ({shot}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const totalFrames = Math.max(1, Math.round(shot.dur * fps));
  const p = Math.min(1, f / totalFrames);

  if (shot.video) {
    return (
      <AbsoluteFill style={{backgroundColor: '#000'}}>
        <OffthreadVideo
          src={staticFile(shot.video)}
          muted
          style={{width: '100%', height: '100%', objectFit: 'cover'}}
        />
      </AbsoluteFill>
    );
  }

  const scale =
    shot.zoom === 'out'
      ? interpolate(p, [0, 1], [1.09, 1.0])
      : shot.zoom === 'none'
      ? 1.0
      : interpolate(p, [0, 1], [1.0, 1.09]);
  const panX = shot.zoom === 'out' ? interpolate(p, [0, 1], [-14, 14]) : interpolate(p, [0, 1], [10, -10]);
  const panY = Math.sin((f / fps) * 0.4) * 3.5;
  const fadeIn = interpolate(f, [0, 10], [0.6, 1], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill style={{backgroundColor: '#111', overflow: 'hidden'}}>
      {shot.image ? (
        <Img
          src={staticFile(shot.image)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            opacity: fadeIn,
            transform: `scale(${scale}) translate(${panX}px, ${panY}px)`,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};

const BoardShot: React.FC<{shot: LongShot}> = ({shot}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const titleSpring = spring({frame: f, fps, config: {damping: 14, stiffness: 150}});
  const items = shot.items || [];
  const sway = Math.sin(t * 1.6) * 2.2;

  return (
    <AbsoluteFill style={{backgroundColor: PAPER, fontFamily: FONT}}>
      <AbsoluteFill
        style={{
          backgroundImage: 'radial-gradient(#DFD7C4 2px, transparent 2.2px)',
          backgroundSize: '32px 32px',
          opacity: 0.75,
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: 56,
          left: 72,
          right: 72,
          textAlign: 'center',
          opacity: titleSpring,
          transform: `translateY(${(1 - titleSpring) * -26}px)`,
        }}
      >
        <span
          style={{
            fontSize: 44,
            fontWeight: 900,
            color: INK,
            borderBottom: `6px solid ${GOLD}`,
            paddingBottom: 6,
          }}
        >
          {shot.title}
        </span>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 168,
          left: 84,
          right: 84,
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: 26,
        }}
      >
        {items.map((it, idx) => {
          const delay = 10 + idx * 14;
          const k = spring({frame: f - delay, fps, config: {damping: 13, stiffness: 165}});
          const visible = f >= delay;
          return (
            <div
              key={idx}
              style={{
                opacity: visible ? Math.min(1, k * 1.4) : 0,
                transform: `translateY(${(1 - k) * 26}px) scale(${0.92 + 0.08 * k})`,
                background: it.highlight ? '#FFF8E1' : '#FFFFFF',
                border: it.highlight ? '3px solid #F59E0B' : '2.5px solid #1E2438',
                borderRadius: 20,
                padding: '24px 28px',
                boxShadow: it.highlight
                  ? '0 10px 0 rgba(245, 158, 11, 0.35)'
                  : '0 8px 0 rgba(24, 26, 42, 0.14)',
              }}
            >
              <div
                style={{
                  display: 'inline-block',
                  background: it.highlight ? '#F59E0B' : shot.accent || '#2F7DE1',
                  color: '#FFFFFF',
                  fontWeight: 900,
                  fontSize: 21,
                  padding: '4px 14px',
                  borderRadius: 10,
                  marginBottom: 10,
                }}
              >
                {it.badge}
              </div>
              <div style={{fontSize: 26, fontWeight: 800, color: INK, lineHeight: 1.2}}>{it.title}</div>
              <div style={{fontSize: 19, fontWeight: 600, color: '#4B5563', marginTop: 8, lineHeight: 1.35}}>
                {it.sub}
              </div>
            </div>
          );
        })}
      </div>

      {/* Cameo nho cua Smart Penguin brand goc o goc duoi phai */}
      <div
        style={{
          position: 'absolute',
          right: 22,
          bottom: -8,
          width: 150,
          height: 150,
          transform: `rotate(${sway}deg)`,
          transformOrigin: '50% 100%',
        }}
      >
        <Img
          src={staticFile('assets/brand_long/cameo_happy.png')}
          style={{width: '100%', height: '100%', objectFit: 'contain', filter: 'drop-shadow(0 8px 14px rgba(0,0,0,0.16))'}}
        />
      </div>
    </AbsoluteFill>
  );
};

export const HybridLong: React.FC<LongStoryboardProps> = ({shots, fps, audio}) => {
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {audio ? <Audio src={staticFile(audio)} /> : null}
      {shots.map((shot) => {
        const from = Math.round(shot.start * fps);
        const durationInFrames = Math.max(1, Math.round(shot.dur * fps));
        return (
          <Sequence key={shot.id} from={from} durationInFrames={durationInFrames}>
            {shot.kind === 'board' ? <BoardShot shot={shot} /> : <ClipShot shot={shot} />}
            <ChapterPill label={shot.chapter} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
