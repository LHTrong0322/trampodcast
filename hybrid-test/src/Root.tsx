import React from 'react';
import {Composition} from 'remotion';
import {HybridLong, LongStoryboardProps} from './HybridLong';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="HybridLong"
      component={HybridLong}
      durationInFrames={30 * 600}
      fps={30}
      width={1280}
      height={720}
      calculateMetadata={({props}) => {
        const p = props as LongStoryboardProps;
        const dur = p.duration || (p.shots || []).reduce((a, s) => Math.max(a, s.start + s.dur), 60);
        return {
          durationInFrames: Math.max(1, Math.round(dur * (p.fps || 30))),
          fps: p.fps || 30,
          width: p.width || 1280,
          height: p.height || 720,
        };
      }}
      defaultProps={{
        title: 'HybridLong',
        fps: 30,
        width: 1280,
        height: 720,
        duration: 60,
        shots: [],
      }}
    />
  );
};
