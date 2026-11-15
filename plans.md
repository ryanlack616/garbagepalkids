# GarbagePal Kids — Plan

AI-generated Garbage Pail Kids-style trading cards. 168 cards across 17 series.

## Stack
Flux Kontext (image gen), static HTML gallery, suggestion/approval system

## Current State
- 168 cards, 17 series generated
- Web gallery built
- Community suggestion system working

## Roadmap
- [ ] New series generation
- [ ] Print-ready card exports
- [ ] Gallery improvements (filtering, favorites)

## Opus 4.8 Expansion (2026-06-01)

_Auto-appended by DEV_SWEEP_2026-06 ENVISION phase. Additive._

**Audit snapshot:** 2 P0 (committed FTP password in `.env:6`+`ftp_deploy.ps1:2` AND Replicate API token `.env:3`, both in history), 2 P1 (Windows font + output paths silently break card generation off-Windows). Live AI-card-generator at garbagepalkids.lol.

### Near-term (audit remediation)

- Rotate the Porkbun FTP password AND revoke+reissue the Replicate token; purge `.env` from git history.
- Port the `C:/Windows/Fonts/*` paths + the `C:\rje\...` output dir to cross-platform resolution (currently silent wrong-font/literal-dir on Linux).

### Mid-term (capability)

- Replace the bare `except` swallows in the deploy size check + font fallback with logged errors; fix the stale `.howell.json` (claims GitHub Pages + `C:\rje\...`; actual is garbagepalkids.lol).
- Flesh out the 3-line `plans.md` placeholder into a real roadmap.

### Long-term (vision)

- Wire the empty Supabase config for server-side suggestion persistence (localStorage fallback works today); grow the card generator into a shareable community tool.

### Next 3 concrete actions

1. Rotate FTP password + revoke Replicate token + scrub history.
2. De-Windows the font + output paths.
3. Fix the silent swallows + stale deploy metadata.
