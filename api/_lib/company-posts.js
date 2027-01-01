// The company's public posts, written in SR Chat and shown on this website. Everything that talks to SR Chat is here, so
// another source (or another address) is a change in config/features.json, not in the pages.
// Nothing of SR Chat's own look or login comes along: text, time and pictures only, checked again here.
const { companyPosts: config } = require('../../config/features.json');

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const TIMEOUT_MS = 4000;
// Preview builds show invented posts, marked as samples, so a layout can be looked at before anything is published.
const isPreview = () => process.env.VERCEL_ENV === 'preview' || process.env.COMPANY_POSTS_SAMPLES === '1';

const text = (v, max) => (typeof v === 'string' ? v.replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, max) : '');
const num = (v) => (Number.isFinite(v) && v > 0 && v < 100000 ? Math.round(v) : null);

function readPost(p, base) {
  if (!p || !UUID.test(p.id) || Number.isNaN(Date.parse(p.publishedAt))) return null;
  const title = text(p.title, 200);
  if (!title) return null;
  const link = typeof p.link === 'string' && /^https:\/\/[^\s"<>]{4,480}$/.test(p.link) ? p.link : null;
  const at = (m, variant) => m.src && isPreview() ? m.src : `${base}/api/bridge/v1/feed/media/${m.id}/${variant}`;
  const media = (Array.isArray(p.media) ? p.media : []).slice(0, 15).filter((m) => m && UUID.test(m.id));
  return {
    id: p.id.toLowerCase(), title, text: text(p.text, 4000), link,
    publishedAt: new Date(p.publishedAt).toISOString(),
    editedAt: p.editedAt && !Number.isNaN(Date.parse(p.editedAt)) ? new Date(p.editedAt).toISOString() : null,
    images: media.filter((m) => m.kind === 'image').map((m) => ({ small: at(m, 'thumb'), full: at(m, 'view'), width: num(m.width), height: num(m.height) })),
    videos: media.filter((m) => m.kind === 'video').map((m) => ({ src: at(m, 'view'), poster: m.poster ? at(m, 'poster') : null })),
    files: media.filter((m) => m.kind === 'document').map((m) => ({ name: text(m.name, 120), pages: num(m.pages) })),
    ...(p.sample === true ? { sample: true } : {}),
  };
}

async function ask(path) {
  const base = new URL(config.baseUrl).origin;
  const res = await fetch(`${base}/api/bridge/v1/feed/${encodeURIComponent(config.workspace)}${path}`, { headers: { accept: 'application/json' }, signal: AbortSignal.timeout(TIMEOUT_MS), redirect: 'error' });
  const body = await res.json().catch(() => null);
  return { status: res.status, body, base };
}

/** {ok, posts, next}; ok is false when SR Chat did not answer, and the page then simply shows no posts. */
async function listPosts({ limit = 12, before = null } = {}) {
  if (!config || config.enabled !== true) return { ok: true, posts: [], next: null };
  if (isPreview()) {
    const all = require('./sample-posts.json').posts.filter((p) => !p.withdrawn).map((p) => readPost({ ...p, sample: true }, '')).filter((p) => p && (!before || p.publishedAt < before));
    return { ok: true, posts: all.slice(0, limit), next: all.length > limit ? all[limit - 1].publishedAt : null };
  }
  try {
    const r = await ask(`?limit=${limit}${before ? `&before=${encodeURIComponent(before)}` : ''}`);
    if (r.status !== 200 || !r.body?.ok || !Array.isArray(r.body.posts)) return { ok: false, posts: [], next: null };
    return { ok: true, posts: r.body.posts.map((p) => readPost(p, r.base)).filter(Boolean), next: typeof r.body.next === 'string' ? r.body.next : null };
  } catch { return { ok: false, posts: [], next: null }; }
}

/** {state: 'ok' | 'withdrawn' | 'missing' | 'down', post?} */
async function onePost(id) {
  if (!config || config.enabled !== true || !UUID.test(id)) return { state: 'missing' };
  if (isPreview()) {
    const p = require('./sample-posts.json').posts.find((x) => x.id === id);
    return !p ? { state: 'missing' } : p.withdrawn ? { state: 'withdrawn' } : { state: 'ok', post: readPost({ ...p, sample: true }, '') };
  }
  try {
    const r = await ask(`/${id}`);
    if (r.status === 410) return { state: 'withdrawn' };
    if (r.status === 404) return { state: 'missing' };
    const post = r.status === 200 && r.body?.ok ? readPost(r.body.post, r.base) : null;
    return post ? { state: 'ok', post } : { state: 'down' };
  } catch { return { state: 'down' }; }
}

module.exports = { listPosts, onePost, readPost, UUID };
