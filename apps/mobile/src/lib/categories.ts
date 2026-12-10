import type { Slot } from '@/types/api';

// Keep in step with CATEGORIES in services/api/app/ai/tagger.py.
export const CATEGORY_SLOT: Record<string, Slot> = {
  't-shirt': 'top',
  shirt: 'top',
  blouse: 'top',
  sweater: 'top',
  hoodie: 'top',
  jacket: 'outerwear',
  coat: 'outerwear',
  blazer: 'outerwear',
  jeans: 'bottom',
  trousers: 'bottom',
  chinos: 'bottom',
  shorts: 'bottom',
  skirt: 'bottom',
  dress: 'one_piece',
  jumpsuit: 'one_piece',
  sneakers: 'shoes',
  boots: 'shoes',
  loafers: 'shoes',
  sandals: 'shoes',
  heels: 'shoes',
  bag: 'accessory',
  hat: 'accessory',
  belt: 'accessory',
  scarf: 'accessory',
};

export const COLORS = [
  'black', 'white', 'grey', 'navy', 'blue', 'light blue', 'beige', 'brown',
  'olive', 'green', 'red', 'burgundy', 'pink', 'yellow', 'orange', 'purple',
];

export const FORMALITY = ['Lounge', 'Casual', 'Smart casual', 'Business', 'Formal'];
