# ImgsCompressor

Canonical site for now: https://imgscompressor.vercel.app/

GitHub Pages also serves this repo at https://waqar3oo.github.io/imgscompressor/. imgscompressor.com is not connected yet. The host used in canonical links lives in `site.config.js`.

A fast, private photo-and-signature compressor — most photos are compressed in under 1 second on a modern device (very large images, tight targets, PNG, or older devices can take longer). You set a maximum size in KB; it gives you a JPEG, WebP, or PNG that stays at or under that limit. Compression runs in your browser — your photo never leaves your device. After the first visit the tool works offline and can be installed as an app.

## Features

- **Exact-KB targeting** for JPEG and WebP (quality search) and PNG (dimension scaling, since PNG keeps original quality). If a browser cannot encode WebP, the tool falls back to JPEG and labels the download correctly.
- **Single and batch** modes: compress up to 100 images with the same settings and download a ZIP. Failed rows are marked and left out of the ZIP.
- **Photo and Signature modes**: signature mode can clean the background and convert to grayscale/black ink.
- **Input your way**: click to choose, drag and drop anywhere on the page, or paste with Ctrl+V / Cmd+V.
- **Output controls**: format (JPEG/WebP/PNG), background fill colour, transparent background for PNG/WebP, exact pixel width × height (fit with background, or centre-crop), and rotate for a single image.
- **Before/after slider**, result size with savings percentage and compression time (per image in Batch, plus total/average summary), and a Share button on devices that support sharing files.
- **Dark mode** that follows your system by default and remembers your choice, plus remembered compression settings. Keyword pages (for example `/compress-image-to-20kb/`) always open with their own preset and mode.
- **Offline/PWA**: a service worker (cache `imgscompressor-v5`) caches the app shell and guide pages after the first visit; the install button appears when the browser offers installation.
- **Privacy**: files are processed locally with the Canvas API. Every image is redrawn, so camera/location metadata (EXIF) is not copied into the download, even when the original was already under the target. Uploaded images and results live only in memory: refreshing or closing the tab clears them (the page warns before unload while undownloaded work exists), even if the page reloads from the offline cache. If the connection drops after load, compression and downloads keep working offline; the first-ever load needs a connection.

## How to use

1. Open the [live site](https://imgscompressor.vercel.app/) in Chrome, Edge, Firefox, or Safari.
2. Drop or paste a photo, or click the box to choose one (JPG, PNG, WebP; HEIC only if your browser can open it).
3. Choose **Photo** or **Signature**, pick an output format, and type a max size in KB or tap a preset (10–200 KB).
4. Optionally set an exact width × height, background colour/transparency, or rotate the image.
5. Press **Compress** (or Ctrl+Enter), check the before/after preview and savings, then **Download** or **Share**. In Batch mode, download individual files or the ZIP.

By default, 1 KB = 1000 bytes. That is the safer choice for government and exam portals, which sometimes count 1000 and sometimes 1024. A file under the 1000-byte definition is also under the 1024-byte definition. Uncheck the box only if a form clearly uses 1024.

Preset chips and guide pages (10/20/25/30/50/100/200 KB, passport photo, signature) are shortcuts, not rules from any agency. Always use the number the form itself prints.

## Repository layout

This is a static site with no build step for the app itself and no server code. **All** of these files are required — it is no longer a single `index.html`:

- `index.html` — homepage shell; the other pages are generated from it.
- `assets/app.css`, `assets/app.js` — styles and the compressor logic.
- `assets/` icons (`favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `logo.svg`, `icon.svg`).
- `sw.js` — service worker for offline use. It resolves paths from its registration scope, so it works at a domain root and under a subpath such as GitHub Pages.
- `site.webmanifest` — PWA manifest (name, icons, shortcuts).
- `site.config.js` — the single host setting used for canonical/Open Graph/sitemap URLs.
- `og-image.png`, `robots.txt`, `sitemap.xml`, `.nojekyll`.
- Generated guide pages: `compress-image-to-{10,20,25,30,50,100,200}kb/`, `passport-photo-size/`, `signature-resize/` (each containing `index.html`).
- Generated trust pages: `about/`, `contact/`, `privacy/`, `terms/`, linked from the site footer (contact: imgscompressor@gmail.com).
- `scripts/build_pages.py` — regenerates the guide and trust pages, homepage copy/schema, footer, `sitemap.xml`, and `robots.txt` from the shell in `index.html`.

## Local preview and rebuilding pages

Serve the folder over HTTP (the service worker and manifest need http://localhost or HTTPS, not `file://`):

```sh
cd imgscompressor
python3 -m http.server 8000
# open http://localhost:8000/
```

After editing the shell in `index.html`, page copy in `scripts/build_pages.py`, or the origin in `site.config.js`, regenerate the pages:

```sh
python3 scripts/build_pages.py
```

Note: the builder deletes any root directory containing an `index.html` that is not a known page, and removes `preview/`. Do not keep hand-made pages or previews inside the repo root.

Quick syntax checks:

```sh
node --check assets/app.js
node --check sw.js
python3 -m py_compile scripts/build_pages.py
```

## Deploy

Any static host works: Vercel, GitHub Pages (Settings → Pages → deploy from branch `main`, folder `/ (root)`), Netlify, or similar. Upload/deploy the whole repository, not just `index.html`, so `assets/`, `sw.js`, and `site.webmanifest` are included. When you change the shell or assets, bump `CACHE_VERSION` in `sw.js` so returning visitors get the new version promptly.

## Limitations

- JPEG output cannot keep transparency; transparent areas use the chosen background colour. Use PNG or WebP with **Transparent** enabled to keep an alpha channel.
- PNG keeps original quality, so a tight KB target is reached by shrinking pixel dimensions, which can look soft. JPEG/WebP usually look better at small sizes.
- WebP encoding is not available in every browser (notably older Safari). In that case the tool produces a JPEG instead and says so in the download name and result.
- Very tight targets (for example a large 4000×3000 photo down to 10 KB) will look soft; the tool may shrink the pixel size to hit the limit.
- If you set an exact pixel size *and* a very small KB target, the file may have to come out smaller than those pixels to stay under the limit.
- HEIC/HEIF opens only when the browser itself can decode it (often Safari; often not Chrome).
- Animated images are not supported (you will get a still frame if the browser decodes one).
- Very large images may be slow or may hit memory limits on older phones. Batch mode processes files one at a time to keep memory use down.
- Offline mode needs one successful online visit first, and a secure context (HTTPS or localhost).

## Privacy

The page does not upload your file and does not call an API to compress it. Settings and theme choice are stored only in your browser's local storage. The service worker caches the app's own pages and assets on your device; it never caches your images.
