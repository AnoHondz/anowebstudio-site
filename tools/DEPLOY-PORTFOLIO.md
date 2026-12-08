# Moving the portfolio to portfolio.anowebstudio.com

Checked on 2026-12-08 (read-only):

| Item | Current state |
|---|---|
| Nameservers | Cloudflare (`hunts`, `raphaela`.ns.cloudflare.com) |
| `anowebstudio.com` | A `75.2.60.5` (Netlify), the business site, deployed from `main` of this repo |
| `www` | Proxied through Cloudflare, 301 to `https://anowebstudio.com/` (Netlify) |
| `portfolio.anowebstudio.com` | No own record: a proxied wildcard answers and returns Cloudflare 404 |
| Email | MX `mx0001/mx0002.neo.space` (Neo). Not touched by this change |

## Plan (no extra cost: Netlify free plan allows more than one site; Cloudflare DNS is free)

1. **Netlify (owner, in the Netlify UI):** Add new site → Import from GitHub → `AnoHondz/anowebstudio-site`,
   branch `main`, **base directory `portfolio-site`**, build command empty, publish directory `.`.
   Then Domain management → Add domain `portfolio.anowebstudio.com`.
2. **Cloudflare DNS (owner approval needed):** add one record
   `CNAME portfolio → <new-site-name>.netlify.app`, **DNS only (grey cloud)** so Netlify can issue the
   Let's Encrypt certificate. A specific record overrides the wildcard for this name only; MX, TXT
   (SPF/DKIM/DMARC) and the apex/www records are unchanged.
3. Netlify issues HTTPS automatically once the CNAME resolves (usually minutes). Turn on "Force HTTPS".
4. **Merge the `portfolio` branch to `main`.** That deploys both sites: the business site gains the
   `/portfolio/*` → `https://portfolio.anowebstudio.com/:splat` 301 redirects, and the new site serves
   `portfolio-site/`. Only merge after step 3 works, or the redirect would point at a site without HTTPS.
5. Verify: home and four case studies load on desktop and phone, `anowebstudio.com/portfolio/scorpred/`
   301s to the subdomain, headers (CSP, HSTS) present, email still delivers (MX unchanged).

## Rollback

Revert the merge commit on `main` (restores `/portfolio` on the business site) and delete the CNAME.
