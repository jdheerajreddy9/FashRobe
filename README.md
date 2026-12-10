# FashRobe

An AI fashion stylist and wardrobe app: scan your clothes into a catalogue,
dress a game-style avatar with them, get outfits for any occasion from what
you own, spot wardrobe gaps, and track deals from affordable US retailers.

Plan: [FashRobe: product and technical plan](https://claude.ai/artifact/3hBeCtXkMQHsV268Mx9MYP)

## Layout

| Path | What |
| --- | --- |
| `apps/mobile` | Expo (React Native, TypeScript) app: Wardrobe, Avatar, Stylist, Deals tabs |
| `services/api` | FastAPI backend and arq background worker (Python 3.12, uv) |
| `docker-compose.yml` | Postgres + pgvector, Redis, MinIO for local development |

## Run it locally

1. Infrastructure: `docker compose up -d`
2. API:
   ```bash
   cd services/api
   cp .env.example .env          # set S3_PUBLIC_ENDPOINT_URL to your LAN IP
   uv sync
   uv run alembic upgrade head      # create or update tables
   uv run fastapi dev app/main.py --host 0.0.0.0
   ```
3. Worker (second terminal): `cd services/api && uv run arq app.worker.WorkerSettings`
4. App:
   ```bash
   cd apps/mobile
   cp .env.example .env          # EXPO_PUBLIC_API_URL=http://<your LAN IP>:8000
   npm install
   npx expo start                # scan the QR code with Expo Go
   ```

Login: leave `SUPABASE_URL` empty for dev mode (no login, one dev user). For real accounts, create a
Supabase project, set `SUPABASE_URL` in `services/api/.env`, and set `EXPO_PUBLIC_SUPABASE_URL` and
`EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY` in `apps/mobile/.env`.

New table or column: edit `app/models.py`, then `uv run alembic revision --autogenerate -m "what changed"`.

Claude credentials: run `ant auth login` (or set `ANTHROPIC_API_KEY` in `services/api/.env`).

Optional ML tagging with Marqo-FashionSigLIP: `uv sync --group ml` (downloads PyTorch).
Without it, scans still work but items arrive with basic tags.

## What works now

- Supabase login (6-digit email code) with a dev mode that skips it; Alembic migrations

- Scan flow: camera, signed upload to storage, worker job that creates items
- Wardrobe grid, tap to equip on a placeholder 2D avatar with slots
- Stylist: rule-based outfit candidates ranked and explained by Claude
- Deals: data model, US retailer list and source interface; no live feeds yet

## Next milestones

1. SAM 3 segmentation endpoint on Modal; tag review screen
2. Skia avatar renderer with real body templates
3. Gap analysis and on-device body analysis (MediaPipe)
4. First deal source (FlexOffers or Sovrn Commerce) and price alerts
