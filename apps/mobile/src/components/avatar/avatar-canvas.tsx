import {
  Canvas,
  Circle,
  Group,
  Image,
  LinearGradient,
  Oval,
  Path,
  RoundedRect,
  Skia,
  useImage,
  vec,
} from '@shopify/react-native-skia';
import { useMemo } from 'react';

import type { AvatarLook, Item, Slot } from '@/types/api';

import { DRAW_ORDER, SHAPES, STAGE, slotRect, type Proportions } from './geometry';

interface Props {
  look: AvatarLook;
  equipped: Partial<Record<Slot, Item>>;
  width: number;
}

/**
 * FashRobe's own stylised character: flat shapes, soft colours, no outlines.
 * Body, then garments in DRAW_ORDER, then hair on top.
 */
export function AvatarCanvas({ look, equipped, width }: Props) {
  const p = SHAPES[look.body_shape];
  const scale = width / STAGE.width;
  const height = STAGE.height * scale;

  return (
    <Canvas style={{ width, height }}>
      {/* Spotlight backdrop and floor platform */}
      <RoundedRect x={0} y={0} width={width} height={height} r={24 * scale}>
        <LinearGradient start={vec(0, 0)} end={vec(0, height)} colors={['#2E2A4F', '#6C5B9E']} />
      </RoundedRect>
      <Group transform={[{ scale }]}>
        <Oval x={30} y={380} width={140} height={20} color="rgba(255,255,255,0.18)" />
        <Body look={look} p={p} />
        {DRAW_ORDER.map((slot) => {
          const item = equipped[slot];
          return item?.cutout_url ? (
            <Garment key={slot} url={item.cutout_url} rect={slotRect(slot, p, item.category)} />
          ) : null;
        })}
        <HairLayer look={look} />
      </Group>
    </Canvas>
  );
}

function Body({ look, p }: { look: AvatarLook; p: Proportions }) {
  const cx = STAGE.width / 2;
  const skin = look.skin_tone;

  const torso = useMemo(() => {
    return Skia.PathBuilder.Make()
      .moveTo(cx - p.shoulder, 100)
      .lineTo(cx + p.shoulder, 100)
      .quadTo(cx + p.waist + 4, 150, cx + p.waist, 175)
      .quadTo(cx + p.hip + 2, 200, cx + p.hip, 215)
      .lineTo(cx - p.hip, 215)
      .quadTo(cx - p.hip - 2, 200, cx - p.waist, 175)
      .quadTo(cx - p.waist - 4, 150, cx - p.shoulder, 100)
      .close()
      .build();
  }, [cx, p]);

  const legGap = 4;
  const legW = p.hip - legGap;

  return (
    <Group>
      {/* Arms */}
      <RoundedRect x={cx - p.shoulder - p.limb} y={102} width={p.limb} height={118} r={p.limb / 2} color={skin} />
      <RoundedRect x={cx + p.shoulder} y={102} width={p.limb} height={118} r={p.limb / 2} color={skin} />
      {/* Legs */}
      <RoundedRect x={cx - legGap - legW} y={205} width={legW} height={165} r={10} color={skin} />
      <RoundedRect x={cx + legGap} y={205} width={legW} height={165} r={10} color={skin} />
      {/* Feet */}
      <Oval x={cx - legGap - legW - 2} y={364} width={legW + 4} height={14} color={skin} />
      <Oval x={cx + legGap - 2} y={364} width={legW + 4} height={14} color={skin} />
      {/* Simple base layer so an empty slot never looks unclothed */}
      <Path path={torso} color="#E9E4F5" />
      <Circle cx={cx - p.shoulder + 2} cy={108} r={p.limb * 0.75} color="#E9E4F5" />
      <Circle cx={cx + p.shoulder - 2} cy={108} r={p.limb * 0.75} color="#E9E4F5" />
      <RoundedRect x={cx - p.hip} y={200} width={p.hip * 2} height={30} r={8} color="#D9D2EC" />
      {/* Neck and head */}
      <RoundedRect x={cx - 8} y={78} width={16} height={26} r={6} color={skin} />
      <Circle cx={cx} cy={52} r={30} color={skin} />
      {/* Face: two eyes and a small smile */}
      <Circle cx={cx - 10} cy={54} r={2.6} color="#2A2333" />
      <Circle cx={cx + 10} cy={54} r={2.6} color="#2A2333" />
      <Smile cx={cx} />
    </Group>
  );
}

function Smile({ cx }: { cx: number }) {
  const path = useMemo(() => {
    return Skia.PathBuilder.Make().moveTo(cx - 7, 65).quadTo(cx, 71, cx + 7, 65).build();
  }, [cx]);
  return <Path path={path} style="stroke" strokeWidth={2} strokeCap="round" color="#2A2333" />;
}

function HairLayer({ look }: { look: AvatarLook }) {
  const cx = STAGE.width / 2;
  const c = look.hair_color;
  switch (look.hair) {
    case 'buzz':
      return <Oval x={cx - 29} y={22} width={58} height={22} color={c} opacity={0.8} />;
    case 'short':
      return (
        <Group>
          <Oval x={cx - 32} y={18} width={64} height={26} color={c} />
          <RoundedRect x={cx - 32} y={30} width={9} height={18} r={4} color={c} />
          <RoundedRect x={cx + 23} y={30} width={9} height={18} r={4} color={c} />
        </Group>
      );
    case 'long':
      return (
        <Group>
          <Oval x={cx - 33} y={17} width={66} height={28} color={c} />
          <RoundedRect x={cx - 37} y={30} width={13} height={74} r={6} color={c} />
          <RoundedRect x={cx + 24} y={30} width={13} height={74} r={6} color={c} />
        </Group>
      );
    case 'bun':
      return (
        <Group>
          <Circle cx={cx} cy={14} r={13} color={c} />
          <Oval x={cx - 31} y={20} width={62} height={24} color={c} />
        </Group>
      );
    case 'curly':
      return (
        <Group>
          {[-22, -11, 0, 11, 22].map((dx) => (
            <Circle key={dx} cx={cx + dx} cy={26 + Math.abs(dx) / 4} r={12} color={c} />
          ))}
          <Circle cx={cx - 29} cy={40} r={9} color={c} />
          <Circle cx={cx + 29} cy={40} r={9} color={c} />
        </Group>
      );
  }
}

function Garment({ url, rect }: { url: string; rect: { x: number; y: number; width: number; height: number } }) {
  const image = useImage(url);
  if (!image) return null;
  return <Image image={image} fit="contain" {...rect} />;
}
