"""
Master build & deploy script for garbagepalkids.lol
────────────────────────────────────────────────────
1. Frame all unframed GPK cards from cards/gpk/
2. Convert framed PNGs to WebP
3. Update manifest.json with framed paths
4. Sync web/ directory (HTML, JS, CSS, manifest, card images)
5. Deploy via FTP

Usage:
  python build_and_deploy.py          # full build + deploy
  python build_and_deploy.py --build  # build only (no deploy)
  python build_and_deploy.py --deploy # deploy only (skip build)
"""

import json
import re
import sys
import shutil
from pathlib import Path
from datetime import datetime

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("ERROR: Pillow not installed. Run: pip install Pillow")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent
CARDS_GPK = ROOT / "cards" / "gpk"
CARDS_SA = ROOT / "cards"
FRAMED_DIR = ROOT / "cards" / "framed"
WEB_DIR = ROOT / "web"
WEB_CARDS = WEB_DIR / "cards"
WEB_FRAMED = WEB_DIR / "cards" / "framed"
MANIFEST = ROOT / "manifest.json"
WEB_MANIFEST = WEB_DIR / "manifest.json"

# ── Card Frame Settings ──
CARD_WIDTH = 750
CARD_HEIGHT = 1050
BORDER_WIDTH = 24
INNER_PADDING = 12
ART_TOP = 100
ART_BOTTOM = 160
CORNER_RADIUS = 20

BORDER_COLOR = (30, 30, 30)
BANNER_BG = (20, 20, 20, 230)
TITLE_COLOR = (255, 220, 50)
SUBTITLE_COLOR = (200, 200, 200)
SERIES_COLOR = (150, 200, 255)
DRIP_COLORS = [
    (0, 200, 80),
    (200, 50, 200),
    (255, 100, 50),
    (50, 200, 255),
]

# Series display names and prefixes (from manifest collections)
SERIES_DISPLAY = {
    "punk": ("Punk Legends", "PK"),
    "gwar": ("GWAR Warriors", "GW"),
    "comedians": ("Comedy Icons", "CM"),
    "bonus": ("Bonus", "BN"),
    "music": ("Musical Misfits", "MU"),
    "suburban-apocalypse": ("Suburban Apocalypse", "SA2"),
    "influencer": ("Influencer Wasteland", "IW"),
    "tiktok": ("TikTok Terrors", "TT"),
    "reality": ("Reality Ruination", "RR"),
    "hollywood": ("Hollywood Has-Beens", "HH"),
    "horror-parodies": ("Horror Classics", "HP"),
    "scifi": ("Sci-Fi Misfits", "SF"),
    "election": ("Election Trash", "ET"),
    "monster-mashup": ("Monster Mash-Up", "MM"),
    "mythical": ("Mythical Mayhem", "MY"),
    "cabbage-rejects": ("Cabbage Rejects", "CR"),
}

WEBP_QUALITY = 90


# ═══════════════════════════════════════════
# FRAMING
# ═══════════════════════════════════════════

def get_font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/impact.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        try:
            return ImageFont.truetype(p, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def draw_drip_effect(draw, y, width, color, count=8):
    import random
    rng = random.Random(hash(color) + y)
    for _ in range(count):
        x = rng.randint(BORDER_WIDTH, width - BORDER_WIDTH)
        drip_w = rng.randint(6, 18)
        drip_h = rng.randint(12, 40)
        draw.ellipse([x - drip_w // 2, y - 4, x + drip_w // 2, y + drip_h], fill=color)
        if rng.random() > 0.5:
            sx = x + rng.randint(-20, 20)
            sy = y + drip_h + rng.randint(4, 16)
            sr = rng.randint(2, 5)
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=color)


def frame_card(art_path, number, name, series_name, prefix):
    """Frame a single card image. Returns (png_path, webp_path)."""
    art = Image.open(art_path).convert("RGBA")

    art_area_w = CARD_WIDTH - 2 * (BORDER_WIDTH + INNER_PADDING)
    art_area_h = CARD_HEIGHT - ART_TOP - ART_BOTTOM - 2 * INNER_PADDING
    art = art.resize((art_area_w, art_area_h), Image.LANCZOS)

    card = Image.new("RGBA", (CARD_WIDTH, CARD_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)

    # Outer card
    draw.rounded_rectangle(
        [0, 0, CARD_WIDTH - 1, CARD_HEIGHT - 1],
        CORNER_RADIUS, fill=(40, 40, 40), outline=BORDER_COLOR, width=BORDER_WIDTH,
    )

    # Art area
    art_x = BORDER_WIDTH + INNER_PADDING
    art_y = ART_TOP
    draw.rectangle(
        [art_x - 2, art_y - 2, art_x + art_area_w + 2, art_y + art_area_h + 2],
        fill=(0, 0, 0), outline=(60, 60, 60), width=2,
    )
    card.paste(art, (art_x, art_y), art)

    # Drips
    drip_color = DRIP_COLORS[number % len(DRIP_COLORS)]
    draw_drip_effect(draw, art_y + art_area_h, CARD_WIDTH, drip_color, count=10)

    # Top banner
    font_number = get_font(28, bold=True)
    font_series = get_font(18)

    # Number badge
    draw.rounded_rectangle(
        [BORDER_WIDTH + 8, 12, BORDER_WIDTH + 80, 50],
        radius=8, fill=(200, 40, 40), outline=(255, 255, 255), width=2,
    )
    draw.text(
        (BORDER_WIDTH + 44, 31), f"#{number}",
        fill=(255, 255, 255), font=font_number, anchor="mm",
    )

    # Series name
    draw.text(
        (CARD_WIDTH // 2, 36), series_name.upper(),
        fill=SERIES_COLOR, font=font_series, anchor="mm",
    )

    # Prefix badge
    draw.rounded_rectangle(
        [CARD_WIDTH - BORDER_WIDTH - 70, 12, CARD_WIDTH - BORDER_WIDTH - 8, 50],
        radius=8, fill=(40, 40, 120), outline=(255, 255, 255), width=2,
    )
    draw.text(
        (CARD_WIDTH - BORDER_WIDTH - 39, 31), prefix,
        fill=(255, 255, 255), font=font_number, anchor="mm",
    )

    # Bottom banner
    banner_y = CARD_HEIGHT - ART_BOTTOM
    banner = Image.new("RGBA", (CARD_WIDTH, ART_BOTTOM), (0, 0, 0, 0))
    banner_draw = ImageDraw.Draw(banner)
    banner_draw.rounded_rectangle(
        [BORDER_WIDTH + 4, 8, CARD_WIDTH - BORDER_WIDTH - 4, ART_BOTTOM - BORDER_WIDTH],
        radius=12, fill=BANNER_BG,
    )
    card.paste(banner, (0, banner_y), banner)
    draw = ImageDraw.Draw(card)

    # Title
    font_title = get_font(44, bold=True)
    title_text = name.upper()
    # Shrink title if too wide
    title_max_w = CARD_WIDTH - 2 * (BORDER_WIDTH + 20)
    while font_title.getlength(title_text) > title_max_w and font_title.size > 20:
        font_title = get_font(font_title.size - 2, bold=True)

    draw.text(
        (CARD_WIDTH // 2, banner_y + 50), title_text,
        fill=TITLE_COLOR, font=font_title, anchor="mm",
        stroke_width=3, stroke_fill=(0, 0, 0),
    )

    # Series subtitle
    draw.text(
        (CARD_WIDTH // 2, banner_y + 90), series_name,
        fill=SUBTITLE_COLOR, font=get_font(22), anchor="mm",
    )

    # Footer
    font_footer = get_font(14)
    draw.text(
        (CARD_WIDTH // 2, CARD_HEIGHT - BORDER_WIDTH - 12),
        f"GARBAGE PAL KIDS: {series_name.upper()}  |  Generated with Flux AI",
        fill=(100, 100, 100), font=font_footer, anchor="mm",
    )

    # Save PNG
    card_rgb = Image.new("RGB", card.size, (30, 30, 30))
    card_rgb.paste(card, mask=card.split()[3])

    safe_name = name.lower().replace(' ', '-').replace("'", "").replace('"', '')
    out_stem = f"GPK-{number:02d}_{safe_name}_framed"

    png_path = FRAMED_DIR / f"{out_stem}.png"
    card_rgb.save(str(png_path), "PNG", quality=95)

    # Save WebP
    webp_path = FRAMED_DIR / f"{out_stem}.webp"
    card_rgb.save(str(webp_path), "WEBP", quality=WEBP_QUALITY, method=6)

    return png_path, webp_path


def frame_all_unframed(manifest_data):
    """Frame all cards that have raw images but no framed version."""
    FRAMED_DIR.mkdir(parents=True, exist_ok=True)

    cards = manifest_data["cards"]
    framed_count = 0
    skipped_count = 0

    for card in cards:
        # Skip SA cards (already framed with different naming)
        if card.get("seriesId") == "sa":
            continue

        # Skip already framed
        if card.get("framed"):
            # Check if framed file actually exists
            framed_path = ROOT / card["framed"]
            if framed_path.exists():
                skipped_count += 1
                continue

        raw_path_str = card.get("raw")
        if not raw_path_str:
            continue

        raw_path = ROOT / raw_path_str
        if not raw_path.exists():
            print(f"  ⚠ Raw not found: {raw_path_str}")
            continue

        series_id = card.get("seriesId", "unknown")
        series_name, prefix = SERIES_DISPLAY.get(series_id, (series_id.title(), series_id[:2].upper()))

        name = card["name"]
        number = card["number"]

        print(f"  🖼 [{prefix}-{number:02d}] {name}")
        png_path, webp_path = frame_card(raw_path, number, name, series_name, prefix)

        # Update manifest entry
        card["framed"] = f"cards/framed/{webp_path.name}"
        card["status"] = "framed"
        framed_count += 1

    print(f"\n  Framed: {framed_count}  Skipped: {skipped_count}")
    return framed_count


# ═══════════════════════════════════════════
# WEB SYNC
# ═══════════════════════════════════════════

def sync_web(manifest_data):
    """Copy all needed files to web/ for deployment."""
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    WEB_CARDS.mkdir(parents=True, exist_ok=True)
    WEB_FRAMED.mkdir(parents=True, exist_ok=True)

    # 1. Copy site files
    site_files = ["index.html", "app.js", "style.css", "suggest.html", "suggest.js", "suggest.css", "404.html"]
    for f in site_files:
        src = ROOT / f
        dst = WEB_DIR / f
        if src.exists():
            shutil.copy2(str(src), str(dst))
            print(f"  📄 {f}")

    # 2. Save manifest
    with open(WEB_MANIFEST, "w") as f:
        json.dump(manifest_data, f, indent=2)
    print(f"  📋 manifest.json ({len(manifest_data['cards'])} cards)")

    # 3. Copy card images to web/cards/
    copied = 0
    for card in manifest_data["cards"]:
        # Copy raw image
        raw = card.get("raw")
        if raw:
            src = ROOT / raw
            # For GPK cards, copy to web/cards/ with proper name
            if src.exists():
                dst = WEB_DIR / raw
                dst.parent.mkdir(parents=True, exist_ok=True)
                if not dst.exists() or dst.stat().st_size != src.stat().st_size:
                    shutil.copy2(str(src), str(dst))
                    copied += 1

        # Copy framed image
        framed = card.get("framed")
        if framed:
            src = ROOT / framed
            if src.exists():
                dst = WEB_DIR / framed
                dst.parent.mkdir(parents=True, exist_ok=True)
                if not dst.exists() or dst.stat().st_size != src.stat().st_size:
                    shutil.copy2(str(src), str(dst))
                    copied += 1

    print(f"  🖼 {copied} card images synced")


# ═══════════════════════════════════════════
# UPDATE METADATA
# ═══════════════════════════════════════════

def update_metadata(manifest_data):
    """Update counts and metadata in manifest."""
    cards = manifest_data["cards"]
    collections = manifest_data.get("collections", [])

    # Update collection descriptions with counts
    for col in collections:
        col_cards = [c for c in cards if c.get("seriesId") == col["id"]]
        col["count"] = len(col_cards)

    # Update generated timestamp
    manifest_data["generated"] = datetime.now().strftime("%Y-%m-%d")

    total = len(cards)
    framed = sum(1 for c in cards if c.get("framed"))
    generated = sum(1 for c in cards if c.get("raw"))

    print(f"\n  📊 {total} total | {framed} framed | {generated} generated")
    return manifest_data


# ═══════════════════════════════════════════
# DEPLOY
# ═══════════════════════════════════════════

def deploy():
    """Deploy web/ to FTP."""
    import ftplib

    env = {}
    env_path = ROOT / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if '=' in line:
                k, v = line.split('=', 1)
                v = v.strip()
                if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                    v = v[1:-1]
                env[k.strip()] = v

    host = env.get('FTP_HOST', 'pixie-ss1-ftp.porkbun.com')
    user = env.get('FTP_USER', '')
    passwd = env.get('FTP_PASS', '')

    if not user or not passwd:
        print('ERROR: FTP_USER / FTP_PASS not found in .env')
        sys.exit(1)

    _RETRY_ERRORS = (ftplib.error_temp, OSError, EOFError, ConnectionError,
                     BrokenPipeError, TimeoutError)

    def connect():
        print(f'  Connecting to {host}...')
        f = ftplib.FTP_TLS(host, timeout=120)
        f.login(user, passwd)
        f.prot_p()
        print(f'  Connected!')
        return f

    def ensure_dir(ftp, path):
        parts = path.strip('/').split('/')
        current = ''
        for part in parts:
            current += f'/{part}'
            try:
                ftp.cwd(current)
            except ftplib.error_perm:
                try:
                    ftp.mkd(current)
                except ftplib.error_perm:
                    pass

    def remote_size(ftp, path):
        try:
            return ftp.size(path)
        except:
            return -1

    ftp = connect()
    remote_dir = '/'
    ensure_dir(ftp, remote_dir)
    ftp.cwd(remote_dir)

    uploaded = 0
    skipped = 0
    errors = 0
    all_files = sorted(f for f in WEB_DIR.rglob('*') if f.is_file())
    total = len(all_files)

    for i, local_path in enumerate(all_files, 1):
        rel = local_path.relative_to(WEB_DIR).as_posix()
        remote_path = f'{remote_dir}/{rel}'
        local_size = local_path.stat().st_size
        parent = '/'.join(remote_path.split('/')[:-1])

        for attempt in range(3):
            try:
                if parent and parent != remote_dir:
                    ensure_dir(ftp, parent)
                    ftp.cwd(remote_dir)

                rsize = remote_size(ftp, remote_path)
                if rsize == local_size:
                    skipped += 1
                    break

                pct = i * 100 // total
                print(f'  ↑ [{i}/{total}] ({pct}%) {rel} ({local_size:,}b)')
                with open(local_path, 'rb') as f:
                    ftp.storbinary(f'STOR {remote_path}', f)
                uploaded += 1
                break
            except _RETRY_ERRORS as e:
                print(f'    ⚠ retry {attempt+1}/3: {e}')
                try:
                    ftp.quit()
                except:
                    pass
                ftp = connect()
                ensure_dir(ftp, remote_dir)
                ftp.cwd(remote_dir)
        else:
            print(f'    ✗ FAILED: {rel}')
            errors += 1

    try:
        ftp.quit()
    except:
        pass

    print(f'\n  ✅ {uploaded} uploaded, {skipped} skipped, {errors} errors')


# ═══════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════

def main():
    args = sys.argv[1:]
    do_build = '--deploy' not in args
    do_deploy = '--build' not in args

    print("═" * 60)
    print("  GARBAGE PAL KIDS — BUILD & DEPLOY")
    print("═" * 60)

    # Load manifest
    manifest_data = json.loads(MANIFEST.read_text())
    total_cards = len(manifest_data["cards"])
    framed_now = sum(1 for c in manifest_data["cards"] if c.get("framed"))
    print(f"\n📦 Manifest: {total_cards} cards, {framed_now} framed\n")

    if do_build:
        # Step 1: Frame unframed cards
        print("─── STEP 1: FRAMING ───")
        newly_framed = frame_all_unframed(manifest_data)

        # Step 2: Update metadata
        print("\n─── STEP 2: METADATA ───")
        manifest_data = update_metadata(manifest_data)

        # Save updated manifest to root
        with open(MANIFEST, "w") as f:
            json.dump(manifest_data, f, indent=2)
        print("  💾 Root manifest.json saved")

        # Step 3: Sync web/
        print("\n─── STEP 3: WEB SYNC ───")
        sync_web(manifest_data)

    if do_deploy:
        # Step 4: Deploy
        print("\n─── STEP 4: DEPLOY ───")
        deploy()

    print("\n" + "═" * 60)
    final_framed = sum(1 for c in manifest_data["cards"] if c.get("framed"))
    print(f"  🎉 DONE! {final_framed}/{total_cards} cards framed & deployed")
    print(f"  🌐 https://garbagepalkids.lol/")
    print("═" * 60)


if __name__ == "__main__":
    main()
