import type { BodyShape, Slot } from '@/types/api';

/** The avatar is drawn in a 200 x 400 design space and scaled to fit. */
export const STAGE = { width: 200, height: 400 } as const;

export interface Proportions {
  shoulder: number; // half-width at the shoulders
  waist: number;
  hip: number;
  limb: number; // arm and leg thickness
}

export const SHAPES: Record<BodyShape, Proportions> = {
  slim: { shoulder: 34, waist: 24, hip: 28, limb: 11 },
  regular: { shoulder: 40, waist: 30, hip: 33, limb: 13 },
  curvy: { shoulder: 37, waist: 28, hip: 42, limb: 14 },
  broad: { shoulder: 48, waist: 36, hip: 36, limb: 16 },
};

export interface Rect {
  x: number;
  y: number;
  width: number;
  height: number;
}

/**
 * Where each slot's garment is drawn. Cut-outs are flat photos, so each is
 * fitted (contain) into its slot box; boxes follow the chosen body shape.
 */
export function slotRect(slot: Slot, p: Proportions, category?: string): Rect {
  const cx = STAGE.width / 2;
  const box = (halfW: number, y: number, h: number): Rect => ({ x: cx - halfW, y, width: halfW * 2, height: h });
  switch (slot) {
    case 'top':
      return box(p.shoulder + p.limb + 4, 96, 120);
    case 'outerwear':
      return box(p.shoulder + p.limb + 10, 92, 138);
    case 'one_piece':
      return box(Math.max(p.shoulder, p.hip) + p.limb, 96, 200);
    case 'bottom':
      return box(p.hip + 8, 198, 172);
    case 'shoes':
      return box(p.hip + 6, 354, 30);
    case 'accessory':
      if (category === 'hat') return box(30, 8, 34);
      if (category === 'belt') return box(p.waist + 6, 196, 16);
      return { x: cx + p.shoulder + 4, y: 200, width: 46, height: 52 }; // bag at the side
  }
}

/** Back-to-front drawing order. */
export const DRAW_ORDER: Slot[] = ['bottom', 'shoes', 'one_piece', 'top', 'outerwear', 'accessory'];

export const SKIN_TONES = ['#F5D6C6', '#E8B998', '#C68E6A', '#A26B47', '#7A4A2E', '#4E2E1C'];
export const HAIR_COLORS = ['#111111', '#2B1D14', '#6B3E1F', '#B8864B', '#E3C27A', '#9A9A9A'];
