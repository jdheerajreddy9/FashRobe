import type { Deal, Item, OutfitSuggestion, Scan } from '@/types/api';

// Set EXPO_PUBLIC_API_URL in apps/mobile/.env, e.g. http://192.168.1.20:8000
// (use your computer's LAN IP so a real phone can reach the API).
const BASE_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  });
  if (!res.ok) {
    throw new Error(`${init?.method ?? 'GET'} ${path} failed: ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  listItems: () => request<Item[]>('/v1/items'),
  createScan: () => request<Scan>('/v1/scans', { method: 'POST' }),
  completeScan: (id: string) => request<Scan>(`/v1/scans/${id}/complete`, { method: 'POST' }),
  getScan: (id: string) => request<Scan>(`/v1/scans/${id}`),
  suggestOutfits: (occasion: string) =>
    request<OutfitSuggestion[]>('/v1/stylist/outfits', {
      method: 'POST',
      body: JSON.stringify({ occasion }),
    }),
  listDeals: () => request<Deal[]>('/v1/deals'),
};

/** Upload a local photo to the signed URL the API returned. */
export async function uploadPhoto(uploadUrl: string, localUri: string) {
  const blob = await (await fetch(localUri)).blob();
  const res = await fetch(uploadUrl, {
    method: 'PUT',
    body: blob,
    headers: { 'Content-Type': 'image/jpeg' },
  });
  if (!res.ok) throw new Error(`Upload failed: ${res.status}`);
}
