# mediabuying.ctrlsolutions-eg.com — free media buying course (sponsored by CTRL Solutions)

Egyptian-Arabic course: 8 parts, 46 lessons, 109 drawn figures, quizzes, glossary, calculators, certificate.
Built 27 Dec 2026 at Islam's request («كورس متكامل شرح بالصور بالتفصيل الممل … برعاية CTRL»).

## Layout
- `content/course.py`: SITE settings (pixel 1448483040694647, GA4 G-E9BB37T159, WhatsApp islammohamedx) and MODULES (part → lessons, slug, nav, title, description, minutes).
- `content/lessons/<module>/<slug>.md`: lesson text. Markdown extras:
  - `{{fig <id> | caption}}` puts figure `figures/<module>/<id>.html` (rendered to WebP).
  - `{{sponsor}}` puts the CTRL ad break (rotates through `content/sponsor.py`, real CTRL numbers only).
  - `::: tip|warn|eg|note|ok` … `:::` boxes; `- [ ] item` becomes a saved checkbox (localStorage).
  - Nested lists need 4-space indents. Keep bold off number+unit inside formulas (`= **310** جنيه`).
- `content/quizzes.py` (5 questions per part, pass mark 4), `content/glossary.py` (~80 terms), `content/sponsor.py` (8 ad breaks).
- `templates/` Jinja2, `static/` css/js/fonts/img, `tools/` scripts, `build/` cached figure and share images, `state/` hashes.

## Build
```
pip install markdown jinja2 pillow playwright --break-system-packages && python3 -m playwright install chromium
python3 build.py            # changed figures + share images + all pages → dist/
python3 build.py --no-og    # faster while writing
python3 tools/shot.py /meta/pixel/ --sel "#s2" --out /tmp/x.png   # screenshot a built page
python3 tools/sheet.py meta-objective g-rsa --out /tmp/sheet.png    # contact sheet of figures
```
Build prints `! unbalanced bold in equation` when a formula's bold breaks the LTR wrapping.

## Figure kit rules (figures/fig.css)
- Numbered markers: `data-n="1"`. Inside `.ar` (RTL) they sit on the left by default; modifiers `.nr .nl .nb .nm .nml .ni .nbc`, `.mpad` keeps text clear of the marker, `.mk` is an inline marker for table headers.
- Never put `data-n` on `.sel`, `.slider`, `<svg>` or anything with `overflow:hidden` (`.win`, `.art`, panels, table wrappers): wrap it instead. `.safe` overlays with a marker need inline `position:absolute`.
- Selected table row = `tr.on` (not `.sel`). Arabic keywords in code-like boxes use `.kw` (monospace breaks Arabic joining).
- Formulas inside Arabic need `<span dir="ltr">`; build.py wraps number-operator-number runs in `.eq` automatically.
- Any change to fig.css re-renders all figures (~1.5 min).

## Deploy (Hostinger u271342724, folder public_html/mediabuying, SSL lifetime)
1. Hostinger connector `hosting_files_generate-upload-url` (username u271342724, domain ctrlsolutions-eg.com) → write {url, auth_key, rest_auth_key} to /tmp/tus-creds.json with umask 077. Never commit it. It lasts about 6 hours.
2. `python3 tools/deploy.py /tmp/tus-creds.json` uploads only changed files (state/deployed.json), assets first, pages next, sitemap and .htaccess last. `--dry` lists them, `--all` re-sends everything.
3. `hosting_cache_clear` (domain ctrlsolutions-eg.com, scope all), then curl the changed pages.
4. `python3 tools/indexnow.py [paths]` (key file in the site root).
Never delete `googlef8106a62f25c1a73.html` (Search Console verification, copy in verify/) or the IndexNow `<key>.txt`.

## Search Console
URL-prefix property https://mediabuying.ctrlsolutions-eg.com/ on ctrlsolutions.eg@gmail.com (HTML file, auto-verified 27 Dec 2026). Sitemap submitted 27 Dec: Success, 63 discovered.
The "Request indexing" quota is shared with the e3lan and service-site jobs on the same Google account (about 11–12 per rolling 24 h): log every request in the project doc claude/mediabuying-course-log.md.

## Content rules (Islam)
- No invented numbers, results or testimonials. Every example is labelled hypothetical («مثال»). Brand names never sit next to performance numbers.
- Contact is WhatsApp only. The e3lan ad packages are not shown or linked here.
