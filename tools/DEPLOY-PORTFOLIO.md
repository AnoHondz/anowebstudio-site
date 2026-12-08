# Moving the portfolio to portfolio.anowebstudio.com

Checked on 2026-12-08 (read-only):

| Item | Current state |
|---|---|
| Nameservers | Cloudflare (`hunts`, `raphaela`.ns.cloudflare.com) |
| `anowebstudio.com` | A `75.2.60.5` (Netlify), the business site, deployed from `main` of this repo |
| `www` | Proxied through Cloudflare, 301 to `https://anowebstudio.com/` (Netlify) |
| `portfolio.anowebstudio.com` | No own record: a proxied wildcard answers and returns Cloudflare 404 |
| Email | MX `mx0001/mx0002.neo.space` (Neo) plus SPF/DKIM/DMARC TXT records. Not touched by this change |

No extra cost: the Netlify free plan allows more than one site and Cloudflare DNS is free.

## Steps

1. **Create the Netlify site (owner, Netlify UI).** Add new site → Import an existing project → GitHub →
   `AnoHondz/anowebstudio-site`.
   - Branch to deploy: **`portfolio`** (the folder only exists on this branch until the merge in step 5)
   - Base directory: **`portfolio-site`**
   - Build command: empty. Publish directory: **`.`** (relative to the base directory)
   - Site name, for example `anotida-portfolio` (gives `anotida-portfolio.netlify.app`)

   Netlify reads `portfolio-site/netlify.toml` (CSP, HSTS and the other headers). The business site is a
   separate Netlify site and is not changed by this step.
2. **Check the `.netlify.app` URL.** Home and the four case studies load, the Film Room videos play and
   seek, and the résumé PDF downloads.
3. **Add the domain.** Netlify → Domain management → Add a domain → `portfolio.anowebstudio.com`
   (choose "external DNS"; do not move nameservers to Netlify).
4. **Add one Cloudflare DNS record (owner).** DNS → Records → Add record:
   - Type `CNAME`, Name `portfolio`, Target `<site-name>.netlify.app`, Proxy status **DNS only (grey cloud)**, TTL Auto

   This specific record overrides the wildcard for this one name only. Do not edit the apex, `www`,
   MX or TXT records. Netlify then issues the Let's Encrypt certificate (usually minutes): Domain
   management → HTTPS → Verify DNS, then turn on **Force HTTPS**.
5. **Merge `portfolio` into `main`** (only after `https://portfolio.anowebstudio.com` works). Then in the
   portfolio site's Netlify settings, Build & deploy → Branches → set the production branch to **`main`**.
   The merge also deploys the business site with 301 redirects: `/portfolio`, `/portfolio/*` and
   `/portfolio-site/*` → the subdomain, and `/tools/*` → 404. Nothing else on the business site changes.
6. **Verify:**
   - `https://portfolio.anowebstudio.com/` and `/scorpred/`, `/ano-web-studio/`, `/content-studio/`, `/ano-desktop/` on desktop and phone
   - `https://anowebstudio.com/portfolio/scorpred/` → 301 → `https://portfolio.anowebstudio.com/scorpred/`
   - `https://anowebstudio.com/` unchanged
   - Response headers include `Content-Security-Policy` and `Strict-Transport-Security`
   - Send a test email to the Neo mailbox (MX unchanged)

## Rollback

Revert the merge commit on `main` (restores `/portfolio` on the business site) and delete the
`portfolio` CNAME. Email and the business site's DNS are never touched.
