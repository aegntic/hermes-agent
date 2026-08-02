# Gallery / Bulk Media Image Download (stdlib)

Use when curating private reference image datasets from web galleries (e.g. photography lookbooks, stock, themed sets) for use as examples in image generation (ComfyUI/Flux/SD, ipadapter refs, style training, etc.).

**Core pattern (pure stdlib, same as rest of skill):** urllib.request for fetch + re for extraction + ThreadPoolExecutor for parallel + exists() for resume.

## Wix sites (common for professional photo galleries)
Many gallery sites (Wix) embed images as:
```
https://static.wixstatic.com/media/ID~mv2.jpg/v1/fill/w_.../ID~mv2.jpg
```
**Reconstruct high-res original:**
```python
def normalize_wix(url):
    m = re.search(r'/media/([^/?#]+)', url)
    if not m: return None
    part = m.group(1).replace('%7E', '~')
    return f'https://static.wixstatic.com/media/{part}'
```
Request the base `.../media/ID~mv2.jpg` — server returns full original.

## Discovery + structured folders
- Fetch main gallery page.
- Extract category links: `re.findall(r'/lookbook/[a-z0-9-]+', html)`
- For each: slug = last path segment → folder `private-refs/{slug}/`
- Extract all `static.wixstatic.com/media/...` from page HTML.
- Dedup by full high-res URL.
- Download only if not exists (resumable).
- Auto-discover beats hard-coded "16 categories" (sites evolve; themes sub-galleries add more).

## Minimal parallel downloader skeleton (adapt from domain_intel.py style)
```python
import urllib.request, re, os
from concurrent.futures import ThreadPoolExecutor

def fetch(url): ...
def normalize... 
def safe_name(part): ...

def download_gallery(url, outdir, max_workers=6):
    os.makedirs(outdir, exist_ok=True)
    html = fetch(url)
    media = re.findall(r'https?://static\.wixstatic\.com/media/[^"\s\)]+', html)
    tasks = []
    for u in media:
        high = normalize_wix(u)
        if not high: continue
        part = high.rsplit('/',1)[-1]
        fname = safe_name(part)
        fpath = os.path.join(outdir, fname)
        if os.path.exists(fpath): continue
        tasks.append((high, fpath, fname))
    def dl_one(args):
        high, fpath, fname = args
        try:
            with urllib.request.urlopen(urllib.request.Request(high, headers=UA), timeout=60) as r:
                open(fpath, 'wb').write(r.read())
            return 1
        except: return 0
    saved = 0
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        for res in ex.map(dl_one, tasks): saved += res
    return saved
```
Run per category or wrap in bulk like `bulk_check`.

## Usage notes from session
- User said "16 categories" — always discover instead; sites have "Lookbooks" + "MORE LOOKBOOK GALLERIES" + themed.
- One discovered link 404'd (teacher); skip gracefully, continue.
- Background the whole run + poll logs when >100 images.
- Total ~600 images across 21 categories in one run (resume-friendly).
- Use for private (not public) ref sets only.

## When to use vs other tools
- This (stdlib) when browser CDP/WebSocket unavailable, or want zero-dep resumable archive.
- Prefer for one-off private dataset pulls before feeding to comfyui / stable-diffusion refs.
- Combine with `web_extract` for page text if needed.

Add to domain_intel.py if frequent: a `media` or `gallery` command using the same bulk + ThreadPool machinery.
