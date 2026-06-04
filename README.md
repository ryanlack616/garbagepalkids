# GarbagePal Kids

**AI-generated Garbage Pail Kids-style trading cards.**

A web gallery of GPK-inspired trading cards generated with Flux Kontext. 168 cards across 17 series, with a suggestion/approval system for community submissions.

## Live

[garbagepalkids.lol](https://garbagepalkids.lol/)

## Series

- Suburban Apocalypse
- Punk
- GWAR
- Comedians
- Music
- …and 12 more

## Stack

- **Frontend:** Static HTML/CSS/JS — card grid with filtering
- **Generation:** Flux Kontext AI image generation
- **Card framing:** `frame_gpk.py` — applies authentic GPK card borders
- **Deployment:** FTP to hosting via `deploy.py` / `ftp_deploy.ps1`
- **Suggestions:** `suggest.html` + `approve.html` with Supabase backend

## Scripts

| Script | Purpose |
|--------|---------|
| `frame_gpk.py` | Apply card frame overlay to generated images |
| `convert_webp.py` | Convert card images to WebP for web |
| `build_manifest.py` | Generate `manifest.json` card index |
| `regen_cards.py` | Regenerate card set from source images |
| `gen_names.py` / `gen_b_names.py` | Generate A-side / B-side card names |
| `deploy.py` | Build and deploy to hosting |
| `build_and_deploy.py` | Full pipeline: build manifest → deploy |

## Structure

```
garbagepalkids/
├── index.html          # Main gallery
├── suggest.html        # Community card suggestions
├── approve.html        # Admin approval panel
├── cards/              # Card images (originals + framed)
├── generator/          # Image generation scripts
├── web/                # Additional web assets
└── manifest.json       # Card metadata index
```

*Created February 2026*
