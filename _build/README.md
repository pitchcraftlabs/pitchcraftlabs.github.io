# Pitchcraft Labs website — source

Static site (HTML + CSS + vanilla JS), hosted free on GitHub Pages.
Folders starting with `_` are not published by GitHub Pages.

## Edit & rebuild
1. Edit content in `_build/build.py` (APPS list = app data; one function per page).
2. Run from the repo root:  `python3 _build/build.py .`
3. Commit / upload the changed files.

Styles: `assets/css/main.css` · Interactions: `assets/js/main.js` · Images: `assets/img/`

## Keep these untouched
- `app-ads.txt` (AdMob verification)
- `spark-chain/privacy.html`, `terms.html`, `delete-data.html` (URLs used in Play Console)

## Moving to WordPress later
- `header()` / `footer()` in build.py  -> `header.php` / `footer.php`
- each page function -> a page template or block pattern
- `main.css` -> theme `style.css`, `main.js` -> enqueue with `wp_enqueue_script`
- pretty URLs (/about/, /apps/, /kriya/) already match WordPress permalinks, so links and SEO carry over.
