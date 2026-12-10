import { create } from 'zustand';

import type { Item, Slot } from '@/types/api';

type Equipped = Partial<Record<Slot, Item>>;

interface AvatarState {
  equipped: Equipped;
  equip: (item: Item) => void;
  unequip: (slot: Slot) => void;
  clear: () => void;
  setAll: (equipped: Equipped) => void;
}

/** What the avatar is currently wearing, one item per slot. */
export const useAvatar = create<AvatarState>((set) => ({
  equipped: {},
  equip: (item) =>
    set((s) => {
      const equipped = { ...s.equipped, [item.slot]: item };
      // A one-piece (dress, jumpsuit) replaces top and bottom, and the reverse.
      if (item.slot === 'one_piece') {
        delete equipped.top;
        delete equipped.bottom;
      } else if (item.slot === 'top' || item.slot === 'bottom') {
        delete equipped.one_piece;
      }
      return { equipped };
    }),
  unequip: (slot) =>
    set((s) => {
      const equipped = { ...s.equipped };
      delete equipped[slot];
      return { equipped };
    }),
  clear: () => set({ equipped: {} }),
  setAll: (equipped) => set({ equipped }),
}));
