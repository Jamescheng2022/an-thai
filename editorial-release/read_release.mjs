// Article overlay only. The caller owns the public domain (or preview auth)
// and the fallback. No public management endpoint is provided.
const REV=/^[a-f0-9]{64}$/;
const PATH=/^(?:(?:zh\/|th\/)?insights\/[a-z0-9]+(?:-[a-z0-9]+)*\.html|assets\/images\/insights\/[a-z0-9]+(?:-[a-z0-9]+)*\.(?:webp|avif|jpe?g|png)|sitemap\.xml)$/;
const TYPES={html:"text/html; charset=utf-8",xml:"application/xml; charset=utf-8",webp:"image/webp",avif:"image/avif",png:"image/png",jpg:"image/jpeg",jpeg:"image/jpeg"};
export function readerPath(pathname) {
  if(!pathname.startsWith("/") || /[%\\]/.test(pathname)) return null;
  const p=pathname.slice(1).replace(/^((?:zh\/|th\/)?insights\/)$/,"$1index.html");
  return PATH.test(p) ? p : null;
}
export async function articleResponse(request,env) {
  if(!["GET","HEAD"].includes(request.method)) return null;
  const key=readerPath(new URL(request.url).pathname);
  if(!key) return null;
  const row=await env.ARTICLE_DB.prepare("SELECT active_revision FROM editorial_release WHERE site = ?").bind("anthai").first();
  if(!row || !REV.test(row.active_revision)) return null;
  const prefix="anthai/releases/"+row.active_revision+"/";
  const obj=await env.ARTICLE_BUCKET.get(prefix+"manifest.json");
  if(!obj || obj.size>1024*1024) return null;
  const m=await obj.json();
  if(m.site!=="anthai" || m.revision!==row.active_revision || !m.files || !Object.hasOwn(m.files,key)) return null;
  const e=m.files[key];
  const b=await env.ARTICLE_BUCKET.get(prefix+"files/"+key);
  if(!b || b.size!==e.bytes || !REV.test(e.sha256)) return null;
  const body=await b.arrayBuffer();
  const digest=await crypto.subtle.digest("SHA-256",body);
  const actual=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,"0")).join("");
  if(actual!==e.sha256) return null;
  const headers={"Content-Type":TYPES[key.split(".").pop()],"X-Content-Type-Options":"nosniff","Cache-Control":"no-store"};
  return new Response(request.method==="HEAD"?null:body,{headers});
}
