#!/usr/bin/env python3
"""Build a preview copy of the comfyhvac.com homepage with the coupon section
replaced by the Instant Estimate section.

Usage:
    curl -sL https://www.comfyhvac.com/ -o live-home.html
    python3 build_homepage.py live-home.html

Writes homepage-preview/index.html (ready for GitHub Pages).
- Swaps <section id="promotions-secondary"> for instant-estimate-section.html
- Points relative links/assets at https://www.comfyhvac.com
- Removes Google Tag Manager so preview visits don't hit Comfy's analytics
- Adds noindex so the copy can't compete with the live site in Google
"""
import re
import sys
from pathlib import Path

LIVE = "https://www.comfyhvac.com"
HERE = Path(__file__).resolve().parent
OUT = HERE / "homepage-preview" / "index.html"


def main(src):
    html = Path(src).read_text(encoding="utf-8")
    section = (HERE / "instant-estimate-section.html").read_text(encoding="utf-8")

    # 1. Replace the coupon section
    start = html.find('<section class="secondary-tools-outer" id="promotions-secondary">')
    if start < 0:
        sys.exit("Coupon section (#promotions-secondary) not found: did the live page change?")
    end = html.find("</section>", start) + len("</section>")
    html = html[:start] + section + html[end:]

    # 2. Strip Google Tag Manager (script loader + noscript iframes + dns-prefetch)
    html, n1 = re.subn(r"<script[^>]*>(?:(?!</script>).)*googletagmanager\.com/gtm\.js(?:(?!</script>).)*</script>",
                       "", html, flags=re.S)
    html, n2 = re.subn(r"<noscript><iframe[^>]*googletagmanager[^>]*>\s*</iframe></noscript>", "", html, flags=re.S)
    html = re.sub(r'<link[^>]*href="https://www\.googletagmanager\.com"[^>]*>', "", html)
    html = re.sub(r"<!-- Google Tag Manager[^>]*-->", "", html)

    # 3. Absolute URLs for root-relative and bare-relative paths
    def absolutize(m):
        attr, q, url = m.group(1), m.group(2), m.group(3)
        # "./" = files that ship with the preview (e.g. ./images/), keep them local
        if re.match(r"(?:[a-z][a-z0-9+.-]*:|//|#|\{|\?|\./)", url, re.I) or url == "":
            return m.group(0)
        url = url if url.startswith("/") else "/" + url
        return f"{attr}={q}{LIVE}{url}{q}"

    html = re.sub(r'\b(href|src|action|data-src|poster)=(["\'])([^"\']*)\2', absolutize, html)
    html = re.sub(r'\b(srcset)=(["\'])([^"\']*)\2',
                  lambda m: f'{m.group(1)}={m.group(2)}' + ", ".join(
                      (LIVE + p.strip() if p.strip().startswith("/") and not p.strip().startswith("//") else p.strip())
                      for p in m.group(3).split(",")) + m.group(2), html)
    html = re.sub(r"url\((['\"]?)/(?!/)", rf"url(\1{LIVE}/", html)

    # 4. noindex (canonical already points at the live homepage)
    html = html.replace("<head>", '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
    if 'name="robots" content="noindex' not in html:
        html = re.sub(r"(<head[^>]*>)", r'\1\n<meta name="robots" content="noindex, nofollow">', html, count=1)

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    (OUT.parent / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    print(f"Wrote {OUT} ({len(html):,} bytes); removed {n1} GTM script(s), {n2} GTM noscript(s)")

    # GitHub Pages serves the repo root, so keep a root copy in sync with homepage-preview/
    import shutil
    shutil.copy2(OUT, HERE / "index.html")
    shutil.copy2(OUT.parent / "robots.txt", HERE / "robots.txt")
    shutil.copytree(OUT.parent / "images", HERE / "images", dirs_exist_ok=True)
    print(f"Synced root copy for GitHub Pages: {HERE / 'index.html'}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "live-home.html")
