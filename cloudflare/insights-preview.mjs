const REV = /^[a-f0-9]{64}$/;
const SLUG = "[a-z0-9]+(?:-[a-z0-9]+)*";
const ARTICLE = new RegExp("^insights/" + SLUG + "\\.html$");
const IMAGE = new RegExp("^assets/images/insights/" + SLUG + "\\.(avif|webp|jpe?g|png)$");
const PAGES = new Set(["index.html", "zh/index.html", "th/index.html", "insights/index.html", "zh/insights/index.html", "th/insights/index.html", "sitemap.xml", "llms.txt"]);
export function allowed(path) { return PAGES.has(path) || ARTICLE.test(path) || IMAGE.test(path); }
export function mapped(pathname) {
  if (pathname.includes("%") || pathname.includes("\\")) return null;
  const file = pathname.slice(1);
  return file === "" || file.endsWith("/") ? file + "index.html" : file;
}
const TYPES = {html:"text/html; charset=utf-8",xml:"application/xml; charset=utf-8",txt:"text/plain; charset=utf-8",avif:"image/avif",webp:"image/webp",jpg:"image/jpeg",jpeg:"image/jpeg",png:"image/png"};
function reply(obj, path, head) {
  return new Response(head ? null : obj.body, {headers:{
    "Content-Type": TYPES[path.split(".").pop()],
    "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
    "X-Robots-Tag": "noindex, nofollow",
  }});
}
async function approved(req, env) {
  const token = env.PREVIEW_TOKEN;
  const supplied = /^Bearer ([A-Za-z0-9_-]{32,128})$/.exec(req.headers.get("Authorization") ?? "")?.[1];
  if (typeof token !== "string" || !/^[A-Za-z0-9_-]{32,128}$/.test(token) || !supplied) return false;
  const encoder = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", encoder.encode(token), {name:"HMAC",hash:"SHA-256"}, false, ["sign","verify"]);
  const expected = await crypto.subtle.sign("HMAC", key, encoder.encode(token));
  return crypto.subtle.verify("HMAC", key, expected, encoder.encode(supplied));
}
export default { async fetch(req, env) {
  const url = new URL(req.url);
  if (req.method !== "GET" && req.method !== "HEAD") return new Response("Method not allowed", {status:405,headers:{Allow:"GET, HEAD"}});
  const file = mapped(url.pathname);
  try {
    if (!env.ORIGIN || !env.PREVIEW_HOST || url.hostname !== env.PREVIEW_HOST) return new Response("Preview only", {status:404});
    if (!await approved(req, env)) return new Response("Unauthorized", {status:401,headers:{"Cache-Control":"no-store","X-Robots-Tag":"noindex, nofollow"}});
    const origin = new URL(env.ORIGIN);
    if (origin.protocol !== "https:" || origin.hostname === url.hostname || origin.username || origin.password || origin.pathname !== "/" || origin.search || origin.hash) throw new Error("invalid origin");
    if (file && allowed(file)) {
      const revision = (await env.DB.prepare("SELECT active_revision FROM editorial_release WHERE site = ?").bind("anthai").first())?.active_revision;
      if (revision && !REV.test(revision)) throw new Error("invalid revision");
      if (revision) {
        const prefix = "anthai/releases/" + revision + "/";
        const manifest = await env.ASSETS.get(prefix + "manifest.json");
        if (!manifest || manifest.size > 1024 * 1024) throw new Error("missing or oversized manifest");
        const data = await manifest.json();
        if (data.revision !== revision || data.site !== "anthai" || !data.files || typeof data.files !== "object") throw new Error("invalid manifest");
        if (Object.hasOwn(data.files, file)) {
          const entry = data.files[file];
          if (!entry || !REV.test(entry.sha256) || !Number.isSafeInteger(entry.bytes) || entry.bytes < 0) throw new Error("invalid manifest entry");
          const obj = await env.ASSETS.get(prefix + "files/" + file);
          if (!obj || obj.size !== entry.bytes || (obj.customMetadata?.sha256 ?? Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",await (await env.ASSETS.get(prefix + "files/" + file)).arrayBuffer())),x=>x.toString(16).padStart(2,"0")).join("")) !== entry.sha256) throw new Error("missing or invalid asset");
          return reply(obj, file, req.method === "HEAD");
        }
      }
    }
    // Fixed origin; do not relay user credentials or follow untrusted redirects.
    const target = new URL(origin);
    target.pathname = url.pathname;
    target.search = url.search;
    const res = await fetch(target, { method:req.method, redirect:"manual", headers:{Accept:req.headers.get("Accept") ?? "*/*"} });
    const headers = new Headers(res.headers);
    headers.delete("Set-Cookie");
    headers.set("X-Robots-Tag", "noindex, nofollow");
    headers.set("Cache-Control", "no-store");
    if (headers.get("Location")) {
      const next = new URL(headers.get("Location"), target);
      if (next.origin === origin.origin) {
        next.protocol = url.protocol;
        next.host = url.host;
        headers.set("Location", next.href);
      }
    }
    return new Response(res.body, {status:res.status, headers});
  } catch {
    return new Response("Preview content temporarily unavailable", {status:503,headers:{"Cache-Control":"no-store","X-Robots-Tag":"noindex"}});
  }
} };
