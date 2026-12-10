# FashRobe

An AI fashion stylist and wardrobe app: scan your clothes into a catalogue,
dress a game-style avatar with them, get outfits for any occasion from what
you own, spot wardrobe gaps, and track deals from affordable US retailers.

![Avatar body shapes, skin tones and hair, two wearing test garments](docs/avatar-preview.png)

Plan: [FashRobe: product and technical plan](https://claude.ai/artifact/3hBeCtXkMQHsV268Mx9MYP)

## Layout

| Path | What |
| --- | --- |
| `apps/mobile` | Expo (React Native, TypeScript) app: Wardrobe, Avatar, Stylist, Deals tabs |
| `services/api` | FastAPI backend and arq background worker (Python 3.12, uv) |
| `services/segmenter` | SAM 3 garment segmentation on a Modal GPU |
| `docker-compose.yml` | Postgres + pgvector, Redis, SeaweedFS (S3) for local development |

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

### Turn on SAM 3 scanning (optional)

Without it, each photo becomes one item. With it, every garment in a photo is
found and cut out. Costs about a cent per scan, inside Modal's free monthly credit.

1. Create a free [Modal](https://modal.com) account and set a $0 spending limit in its billing settings.
2. Create a free [Hugging Face](https://huggingface.co) account, open
   [facebook/sam3](https://huggingface.co/facebook/sam3) and accept the licence, then make a read token.
3. In Modal, add a secret named `huggingface` with `HF_TOKEN` set to that token.
4. Deploy: `cd services/segmenter && uv sync && uv run modal setup && uv run modal deploy app.py`.
   Copy the endpoint URL it prints.
5. In Modal, create a proxy auth token. In `services/api/.env` set
   `SEGMENTATION_URL=<endpoint URL>` and `SEGMENTATION_TOKEN=<token id>.<token secret>`.

Optional ML tagging with Marqo-FashionSigLIP: `uv sync --group ml` (downloads PyTorch).
Without it, scans still work but items arrive with basic tags.

## What works now

- Supabase login (6-digit email code) with a dev mode that skips it; Alembic migrations

- Scan flow: camera, signed upload, SAM 3 cut-outs per garment (once deployed), colour tagging, review screen to fix tags
- Avatar: original 2D character drawn with Skia (4 body shapes, 6 skin tones, 5 hairstyles) wearing your scanned cut-outs; slot menu with item carousel, randomise, saved looks, "Try it on" from the stylist
- Stylist: rule-based outfit candidates ranked and explained by Claude
- Deals: data model, US retailer list and source interface; no live feeds yet

## Next milestones

1. Gap analysis and on-device body analysis (MediaPipe)
2. First deal source (FlexOffers or Sovrn Commerce) and price alerts
