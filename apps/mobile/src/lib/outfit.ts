import type { Item, Slot } from '@/types/api';

export type Equipped = Partial<Record<Slot, Item>>;

const pick = <T,>(xs: T[]): T | undefined => xs[Math.floor(Math.random() * xs.length)];

/** A random but valid outfit: either top + bottom or a one-piece, plus shoes, maybe a layer and accessory. */
export function randomOutfit(items: Item[]): Equipped {
  const by = (slot: Slot) => items.filter((i) => i.slot === slot && i.status === 'active');
  const onePiece = by('one_piece');
  const useOnePiece = onePiece.length > 0 && (by('top').length === 0 || Math.random() < 0.3);
  const out: Equipped = useOnePiece
    ? { one_piece: pick(onePiece) }
    : { top: pick(by('top')), bottom: pick(by('bottom')) };
  out.shoes = pick(by('shoes'));
  if (Math.random() < 0.5) out.outerwear = pick(by('outerwear'));
  if (Math.random() < 0.4) out.accessory = pick(by('accessory'));
  for (const k of Object.keys(out) as Slot[]) if (!out[k]) delete out[k];
  return out;
}

export function equippedFromIds(items: Item[], ids: string[]): Equipped {
  const out: Equipped = {};
  for (const item of items) if (ids.includes(item.id)) out[item.slot] = item;
  return out;
}
