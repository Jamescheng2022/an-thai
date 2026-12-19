# An-Thai Cloudflare insights overlay: isolated pilot only

The production site and its workflows are not changed by this branch. Reuse the existing, escaped Python Insights renderer and full SEO finalizer instead of accepting AI-rendered HTML or reimplementing design in JavaScript.

1. Pin the exact deployed main commit. Use separate clean baseline and candidate checkouts of that SHA. From each run `node scripts/build-static.cjs`. In candidate, first add a valid structured editorial JSON and rights-cleared raster images under `assets/images/insights/`. Test mobile art and site copy in English, Chinese and Thai; existing article canonical remains the English `/insights/<slug>.html`, while catalog and home are localized. This pilot must not invent localized article URLs.
2. Run `python3 scripts/export-insights-overlay.py --baseline <baseline>/dist --dist <candidate>/dist --out <new-output-dir>`. Review candidate vs baseline diffs and references. This command expects trusted compiler output, never arbitrary HTML or R2 uploads from the editorial agent. Keep old articles and existing assets. Not a full-site snapshot.
3. Use bindings `DB` and `ASSETS` in an isolated preview Worker. The Worker accepts only its configured exact `PREVIEW_HOST`; `ORIGIN` must be a fixed, trusted HTTPS origin with no path (do not point it to the Worker). Three steps protect staging: exact host, a high-entropy base64url `PREVIEW_TOKEN` scoped only for this isolated pilot, and no indexing. Store the token as a Worker secret. Automated QA can attach `Authorization: Bearer <token>` to every preview request, including assets. Without a valid token the page returns 401. Use Cloudflare Access rather than a bearer token if a click-to-open human preview is required. No secrets or concrete Cloudflare identifiers in this repo.
4. A trusted release service uploads the manifest and exact files under `anthai/releases/<revision>/` into the private bucket. Each file needs custom R2 metadata `sha256` equal to the manifest SHA-256. Validate all keys and digest/size before atomically activating. D1 is only an active pointer, not a public editorial mutation API:
   ```sql
   CREATE TABLE IF NOT EXISTS editorial_release (
     site TEXT PRIMARY KEY CHECK (site = 'anthai'),
     active_revision TEXT NOT NULL CHECK (length(active_revision)=64)
   );
   ```
   Conditional compare-and-set updates prevent competing writes. Check pointer before overwriting and retain prior revision for rollback. To rollback first preview activation, remove only the isolated preview's pointer; later rollback can set the prior verified revision.
5. Smoke-test known previous article, candidate article, three catalogs and home pages, sitemap, llms, images, canonical and unrelated/contact routes. Confirm preview denies mutation, draft remains private, malformed manifest fails closed, no redirect loop, and rollback removes candidate from article/index/SEO views. No production cutover is part of this branch.

Editorial handoff still requires a scoped ingest interface and trusted renderer job. The agent may submit structured content, never supply HTML, static overlays, worker code, D1 credentials, or arbitrary object keys. Retain the current publisher until there is a successful preview rehearsal and approved cutover. Production needs a separate deployment gate; this preview Worker deliberately refuses production hosts and emits noindex.
