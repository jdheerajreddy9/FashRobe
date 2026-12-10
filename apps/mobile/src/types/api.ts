// Mirrors the Pydantic schemas in services/api/app/schemas.py.
// Later: generate this file from the API's OpenAPI schema.

export type Slot = 'top' | 'outerwear' | 'bottom' | 'shoes' | 'accessory' | 'one_piece';

export interface Item {
  id: string;
  category: string;
  slot: Slot;
  colors: string[];
  pattern: string | null;
  material: string | null;
  formality: number | null;
  seasons: string[];
  cutout_url: string | null;
  status: 'active' | 'laundry' | 'donated';
}

export type ItemUpdate = Partial<
  Pick<Item, 'category' | 'slot' | 'colors' | 'pattern' | 'material' | 'formality' | 'seasons' | 'status'>
>;

export interface Scan {
  id: string;
  status: 'uploaded' | 'processing' | 'done' | 'failed';
  upload_url?: string;
  item_ids: string[];
}

export interface OutfitSuggestion {
  item_ids: string[];
  reason: string;
}

export interface Deal {
  product_id: string;
  title: string;
  brand: string | null;
  price: number;
  currency: string;
  affiliate_url: string;
  image_url: string | null;
  below_target: boolean;
}

export type BodyShape = 'slim' | 'regular' | 'curvy' | 'broad';
export type Hair = 'buzz' | 'short' | 'long' | 'bun' | 'curly';

export interface AvatarLook {
  body_shape: BodyShape;
  skin_tone: string; // #RRGGBB
  hair: Hair;
  hair_color: string; // #RRGGBB
}

export interface Outfit {
  id: string;
  name: string | null;
  item_ids: string[];
  occasion: string | null;
  source: 'ai' | 'manual';
}
