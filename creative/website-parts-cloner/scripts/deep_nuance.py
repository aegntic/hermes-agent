#!/usr/bin/env python3
"""Pass-2 CloakBrowser nuance capture for aesthetic-blanks.

Usage:
  python3 deep_nuance.py https://example.com/ [slug]

Writes: aesthetic-blanks/_capture/<slug>/nuances.json
(+ optional viewport screenshots under screenshots/)

Extracts: CSS vars, fonts, bigType sizes, stack libs, sticky chrome,
animEls / slider dots, top colors, scroll transform samples.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlparse

from cloakbrowser import launch

ORIGIN = (sys.argv[1] if len(sys.argv) > 1 else "https://example.com").rstrip("/")
SLUG = (
    sys.argv[2]
    if len(sys.argv) > 2
    else urlparse(ORIGIN).netloc.replace("www.", "").split(".")[0]
)

CANDIDATES = [
    Path("/home/ae/AE/03_Vault/aesthetic-blanks"),
    Path.cwd(),
]
ROOT = next(
    (p for p in CANDIDATES if (p / "README.md").exists() or p.name == "aesthetic-blanks"),
    Path.cwd(),
)
OUT = ROOT / "_capture" / SLUG
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "screenshots").mkdir(exist_ok=True)

NUANCE_JS = """() => {
  const abs = (u) => { try { return new URL(u, location.href).href; } catch { return u; } };
  const cssVars = {};
  const root = getComputedStyle(document.documentElement);
  for (const k of root) {
    if (k.startsWith('--')) cssVars[k] = root.getPropertyValue(k).trim();
  }
  const fonts = new Set();
  [...document.querySelectorAll('body, body *')].slice(0, 200).forEach(el => {
    const f = getComputedStyle(el).fontFamily;
    if (f) fonts.add(f.split(',')[0].replace(/["']/g, '').trim());
  });
  const scripts = [...document.querySelectorAll('script[src]')].map(s => s.src);
  const libs = {
    gsap: !!(window.gsap || window.GreenSockGlobals),
    framer: scripts.some(s => /framer/i.test(s)),
    lenis: !!(window.Lenis || document.documentElement.classList.contains('lenis')),
    webflow: !!(window.Webflow),
    jquery: !!(window.jQuery),
    next: scripts.some(s => /_next/i.test(s)),
    scrollTrigger: scripts.some(s => /ScrollTrigger/i.test(s)),
  };
  const animEls = [...document.querySelectorAll('*')].filter(el => {
    const s = getComputedStyle(el);
    const cls = (el.className || '').toString();
    return (s.animationName && s.animationName !== 'none')
      || cls.includes('w-slider')
      || (s.transitionDuration && s.transitionDuration !== '0s' && s.transitionProperty !== 'all');
  }).slice(0, 60).map(el => {
    const s = getComputedStyle(el);
    return {
      tag: el.tagName.toLowerCase(),
      cls: (el.className || '').toString().slice(0, 120),
      text: (el.innerText || '').trim().slice(0, 60),
      animation: s.animationName,
      transition: s.transition,
      transform: s.transform,
      opacity: s.opacity,
    };
  });
  const bigType = [...document.querySelectorAll('h1,h2,p,span,div,a')].filter(el => {
    const fs = parseFloat(getComputedStyle(el).fontSize);
    const t = (el.innerText || '').trim();
    return fs >= 36 && t.length > 0 && t.length < 40;
  }).slice(0, 40).map(el => {
    const s = getComputedStyle(el);
    return {
      text: (el.innerText || '').trim().slice(0, 40),
      fontSize: s.fontSize,
      fontFamily: s.fontFamily.slice(0, 60),
      color: s.color,
      fontWeight: s.fontWeight,
    };
  });
  const colors = new Map();
  [...document.querySelectorAll('body, body *')].slice(0, 300).forEach(el => {
    const s = getComputedStyle(el);
    for (const prop of ['color', 'backgroundColor']) {
      const v = s[prop];
      if (v && v !== 'rgba(0, 0, 0, 0)' && v !== 'transparent') {
        colors.set(v, (colors.get(v) || 0) + 1);
      }
    }
  });
  const sticky = [...document.querySelectorAll('*')].filter(el => {
    const p = getComputedStyle(el).position;
    return p === 'fixed' || p === 'sticky';
  }).slice(0, 20).map(el => ({
    tag: el.tagName,
    cls: (el.className || '').toString().slice(0, 80),
    pos: getComputedStyle(el).position,
    text: (el.innerText || '').trim().slice(0, 40),
  }));
  return {
    title: document.title,
    url: location.href,
    cssVars,
    fonts: [...fonts],
    libs,
    scripts: scripts.slice(0, 30),
    animEls,
    bigType,
    topColors: [...colors.entries()].sort((a,b)=>b[1]-a[1]).slice(0, 25),
    sticky,
    hasSliderDots: !!document.querySelector('.w-slider-dot, [class*="slider-dot"]'),
  };
}"""


def main() -> None:
    browser = launch(headless=True)
    page = browser.new_page()
    page.set_viewport_size({"width": 1440, "height": 900})
    results = {"origin": ORIGIN, "slug": SLUG, "pass": 2, "pages": {}}

    for path in ["/", "/about"]:
        url = ORIGIN if path == "/" else ORIGIN + path
        print("nuance", url)
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
        except Exception as e:
            print("skip", path, e)
            continue
        page.wait_for_timeout(3000)
        page.evaluate("() => window.scrollTo(0, document.body.scrollHeight * 0.35)")
        page.wait_for_timeout(600)
        page.evaluate("() => window.scrollTo(0, 0)")
        page.wait_for_timeout(400)
        data = page.evaluate(NUANCE_JS)
        scroll = []
        for pct in [0, 0.25, 0.5, 0.75, 1.0]:
            sample = page.evaluate(
                f"""async () => {{
              const max = document.documentElement.scrollHeight - innerHeight;
              const y = Math.round(max * {pct});
              window.scrollTo(0, y);
              await new Promise(r => setTimeout(r, 400));
              const items = [...document.querySelectorAll('h1,h2,p,div,a')].filter(el => {{
                const s = getComputedStyle(el);
                return (s.transform && s.transform !== 'none') || parseFloat(s.opacity) < 0.99;
              }}).slice(0, 25).map(el => {{
                const s = getComputedStyle(el);
                return {{
                  text: (el.innerText||'').trim().slice(0, 40),
                  transform: s.transform,
                  opacity: s.opacity,
                  fontSize: s.fontSize,
                }};
              }});
              return {{ pct: {pct}, scrollY: y, items }};
            }}"""
            )
            scroll.append(sample)
        data["scrollSamples"] = scroll
        results["pages"][path] = data
        page.screenshot(
            path=str(OUT / "screenshots" / f"nuance{path.replace('/', '_') or '_home'}.png"),
            full_page=False,
        )

    out = OUT / "nuances.json"
    out.write_text(json.dumps(results, indent=2))
    print("Wrote", out)
    browser.close()


if __name__ == "__main__":
    main()
