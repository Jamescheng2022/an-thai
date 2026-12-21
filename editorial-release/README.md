# An-Thai: independent editorial release v2

This branch does not re-enable the old T3 schedule or change the production Vercel deployment. Precast.World old-site publication is out of scope. Use the site build for rendition only; daily publish will be an article-only release, not a site redeploy.

1. Start from the current site content and the complete production sitemap. Render actual EN/ZH/TH article pages, their three indexes, the site sitemap, and licensed images. Do not use untranslated fallback bodies.
2. Run `package_release.py BUILD PACKAGES SLUG --origin-sitemap LIVE_SITEMAP --image assets/images/insights/SLUG-hero.webp ...`. Add `--prior PACKAGES/PREVIOUS_REVISION` for subsequent releases to preserve all prior editorial files.
3. The uploader must write article files into an immutable revision prefix, then its manifest last. No changes to live routes until a reader that handles EN/ZH/TH is wired. A publication identity should own only the An-Thai article bucket and its publish operation, not the Cloudflare account or GitHub/Vercel credentials. An authenticated private caller admits releases and invokes `stage_release.mjs`, which verifies all stored objects and atomically compares and swaps the active revision. Rollback requires a previously validated v2 revision or a routing fallback to origin at initial cutover. A separate edge reader must not expose any activation method.
4. Do not promote the existing Dec 19 staging Worker as-is: its current article allowlist handles English only, it serves only its protected preview hostname, and it has no writer. Do not reuse broad shared credentials or weaken the preview token.
5. Only report live after the real public Insights indexes link to full EN/ZH/TH bodies, actual licensed images respond, and old public routes remain intact. A PR, fixture and preview do not count.

Checks: `python -m unittest -v` and `node --test test_stage_release.mjs`. They cover scoped assets, three locales, previous content and formal sitemap preservation, repeat idempotence, corruption rejection, compare-and-swap, and rollback. Tests use fixtures; no production or staging changes are made by them.
