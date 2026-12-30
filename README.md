# CTRL Solutions — studio reels wall

The "Latest from the studio" section on ctrlsolutions-eg.com: a wall of vertical reels with muted previews,
a player, filters and real view counts.

Live on:
- `/` and `/ar/` (home, 12 reels shown, "Show all reels" opens the rest)
- `/services/video-production/` and `/ar/services/video-production/` (compact version, 8–10 shown)

## Items

The list lives in `build/gen.py` (`R`): 18 reels, in display order.
- 11 self-hosted videos (CTRL watermark top-right): sama-opening, prizero-surface, euro-brands, dd-china,
  prizero-latitude, dd-wholesale, hefny-mix, moez, one-day, freshii, davinci
- 3 Facebook reels of Zakharef Al Nasr (embedded with the official video plugin)
- 4 Instagram reels by Mostafa Hefny (embedded with the official Instagram embed)

View counts were read from Instagram and Facebook on 30 December 2026 and are written into `R`.
The total on the page (1.6M+, from 1,615K) is their sum; it is written by hand in `gen.py` (`total_n`). Reels under 10K views show no badge.

## Pipeline

1. `build/process.py` — encodes each source into `out/<slug>.mp4` (720×1280, x264 CRF 26–28, AAC 96k,
   faststart, watermark `build/wm.png`), `out/<slug>-p.mp4` (first 6 s, 360×640, no audio) and
   `out/<slug>.webp` (poster, 540×960).
2. `build/gen.py` — writes `build/block_{en,ar}.html` (home) and `build/block_svc_{en,ar}.html` (service page),
   including the VideoObject JSON-LD.
3. `build/assemble.py` — takes the current live pages (`/tmp/live_{en,ar}.html`, `/tmp/vp_{en,ar}.html`),
   replaces the old studio block, adds the studio CSS/JS tags, writes `preview/*.html`.
   Always fetch the live pages again right before assembling: other jobs edit them.
4. `build/shot.py` — screenshots of the preview pages with Playwright (`lang=`, `mobile=1`, `click=`, `pg=svc`).
5. `build/deploy.py` — uploads with TUS (8 MB parts). Credentials come from the Hostinger connector
   (`hosting_files_generate-upload-url`), kept in `/tmp/tus-creds.json` (chmod 600), never in git.
6. `verify/live_check.py` — opens the live pages and checks previews, the player and the embeds.

Media on the server: `public_html/assets/studio/v/` (not in git). Code: `public_html/assets/studio/studio.{css,js}`.
