# anowebstudio.com

This repository contains two independently served static sites.

| Site | Entry point | Assets and source |
| --- | --- | --- |
| Ano Web Studio | `index.html` | `studio.css`, `site.js`, `ui/`, `work/` |
| Engineering portfolio | `portfolio-site/index.html` | `portfolio-site/assets/` and `tools/build_portfolio.py` |

Edit portfolio content in the generator, then run `python tools/build_portfolio.py`. This writes the homepage and four case studies. The original studio logo is `ano-webstudio.png`. The decorative illustration is separate in `ui/studio-sculpture.png`.

## Local review

Run the two servers in separate terminals from the repository root.

```sh
python -m http.server 8791 --bind 127.0.0.1
python -m http.server 8795 --bind 127.0.0.1 --directory portfolio-site
```

Open the studio at http://127.0.0.1:8791/ and the portfolio at http://127.0.0.1:8795/. The studio’s `/ano` shortcut is a Netlify redirect. The basic Python server does not implement redirects. On localhost the contact form skips delivery.

With Playwright and its Chromium runtime installed, run `python tools/qa_studio.py` and `python tools/qa_portfolio.py http://127.0.0.1:8795`.

## Production

The repository is linked to Netlify. A push to `main` can publish changes automatically. Check both sites locally before release.

The studio uses Netlify Forms (`free-preview`). Public contact links and the email fallback use anowebstudio@gmail.com. Notification recipients are configured separately in Netlify.
