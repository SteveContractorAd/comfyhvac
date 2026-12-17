# Comfy HVAC: Instant Estimate homepage preview

A full copy of the comfyhvac.com homepage with the "Stay Comfy and Save Money" coupon
section swapped for the **Comfy Instant Estimate** section.

| File | What it is |
|---|---|
| `homepage-preview/index.html` | The page to deploy (GitHub Pages serves it as the site root) |
| `homepage-preview/robots.txt` | Blocks crawlers |
| `homepage-preview/images/` | The heat pump photo used in the section |
| `instant-estimate-section.html` | The section on its own (CSS + HTML + JS); hand this to Comfy's web dev |
| `build_homepage.py` | Rebuilds the preview from a fresh copy of the live page |
| `instant-estimate-mockup.html` | Earlier standalone mockup |

## Deploy to GitHub Pages
Live preview: https://stevecontractorad.github.io/comfyhvac/ (Pages serves `main`, repo root).

`build_homepage.py` writes `homepage-preview/` and also copies `index.html`, `robots.txt` and
`images/` to the repo root, which is what Pages serves. After a rebuild:
```bash
git add -A && git commit -m "Rebuild homepage preview" && git push
```

## How the preview works
- CSS, images, scripts and menu links load from the live comfyhvac.com, so it looks and
  behaves like the real site. Clicking any menu link goes to the live site.
- Google Tag Manager is removed, so preview visits don't show up in Comfy's analytics.
- `noindex, nofollow` + robots.txt keep the copy out of Google (duplicate content); the
  canonical tag still points at comfyhvac.com.
- Housecall Pro booking and chat widgets are still live: anything booked there is real.

## Rebuild after the live site changes
```bash
curl -sL https://www.comfyhvac.com/ -o /tmp/live-home.html
python3 build_homepage.py /tmp/live-home.html
```

## Before the section goes on the real site
- Replace the demo price ranges (`EQUIP` in the script) with Comfy's real installed ranges.
- Upload `images/heat-pump-installation-san-ramon.webp` to WordPress media and change the `<img src>`.
- Wire the contact step to the CRM / lead inbox (the `TODO` in the submit handler).
- Put the section where `<section id="promotions-secondary">` is now. Its 100px bottom padding
  on desktop clears the next section's wave, which is pulled up by the theme's `margin-top: -100px`.
- The section's CSS also swaps the next section's wave image (`#home-top-content::before`) for a copy
  whose white cap is recolored to the section background (#f3f6fb), so the color runs right to the
  curve. It only applies when the wave follows this section; other pages keep the original wave.
