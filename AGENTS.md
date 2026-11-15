# AGENTS.md — garbagepalkids

> Scaffolded from disk facts on 2026-11-15. UNVERIFIED means: written from the filesystem, not from understanding. Verify before trusting.

## Top level

```
.env .env.example .git .github .gitignore .howell.json 404.html CNAME README.md __pycache__ _push_update.py _quick_deploy.py app.js approve.css approve.html approve.js build_and_deploy.py build_manifest.py cards convert_webp.py deploy.py deploy_resilient.py frame_gpk.py ftp_deploy.ps1 gen_b_names.py gen_names.py generator index.html manifest.json plans.md project.json regen_cards.py style.css suggest.css suggest.html suggest.js supabase_schema.sql web worker
```

## Type (guessed from markers)

- UNVERIFIED: no build markers found; may be misclassified or not a software project.

## From README.md (verbatim head)

```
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
| `build_and_deploy.py` | Full pipeline: build manifest
```

## Recent commits (git log, verbatim)

```
9ec7992 Add CNAME for GitHub Pages (garbagepalkids.lol)
80d8122 feat: favorites on main gallery
1979bb5 feat: replace Supabase voting with CF Worker + KV (gpk-votes.minarealm.workers.dev)
b2f43f5 docs: add plans.md
6b8c68c chore: gen/regen updates, add howell config
34bf558 Batch update: new cards, framed artwork, approval UI, web deployment
c2ec504 Fix suggest page: series dropdown + purge remaining rlv.lol refs
66a3ef5 Add 25 new series (66 cards), migrate to garbagepalkids.lol, add suggest page
```

## What agents should know

- **UNVERIFIED — verify by reading the code, not this file.**
- What this project is for: UNVERIFIED
- How to verify current state (tests/build): UNVERIFIED
- What NOT to touch: UNVERIFIED
- Working conventions (style, naming, tests): UNVERIFIED

## Red flags found on disk

- total size: 1.3G
- zero-byte files (excluding venv/node_modules): 2

Fill in the UNVERIFIED sections by reading the code. Do not treat this file as ground truth until they are gone.
