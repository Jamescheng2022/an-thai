// Server-only core. Bind it to a dedicated An-Thai publisher, never a public
// fetch route or a general-purpose SQL/put endpoint.
const REV=/^[a-f0-9]{64}$/;
const ROUTE=/^(?:(?:zh\/|th\/)?insights\/[a-z0-9]+(?:-[a-z0-9]+)*\.html|assets\/images\/insights\/[a-z0-9]+(?:-[a-z0-9]+)*\.(?:webp|avif|jpe?g|png)|sitemap\.xml)$/;
const SITE="anthai";
const enc=new TextEncoder();
async function sha(value) {
  const b=await crypto.subtle.digest("SHA-256",value);
  return Array.from(new Uint8Array(b),c=>c.toString(16).padStart(2,"0")).join("");
}
function stable(value) {
  if (value && typeof value === "object") return '{'+Object.keys(value).sort().map(k=>JSON.stringify(k)+':'+stable(value[k])).join(',')+'}';
  return JSON.stringify(value);
}
function revision(value) {
  if (typeof value !== "string" || !REV.test(value)) throw Error("invalid revision");
  return value;
}
const prefix=r=>"anthai/releases/"+revision(r)+"/";
async function checked(bucket,m) {
  if (!m || m.site!==SITE || !m.files || Array.isArray(m.files)) throw Error("invalid site");
  const root=prefix(m.revision);
  const paths=Object.keys(m.files);
  if (paths.length<8 || paths.length>5000 || await sha(enc.encode(stable(m.files)))!==m.revision) throw Error("invalid manifest hash or size");
  for (const x of paths) {
    if (!ROUTE.test(x)) throw Error("forbidden route: "+x);
    const expected=m.files[x];
    if (!REV.test(expected.sha256) || !Number.isSafeInteger(expected.bytes) || expected.bytes<=0 || expected.bytes>8*1024*1024) throw Error("invalid expected asset");
    const object=await bucket.get(root+"files/"+x);
    if (!object || object.size!==expected.bytes || await sha(await object.arrayBuffer())!==expected.sha256) throw Error("missing or invalid: "+x);
  }
  return root;
}
async function verifiedManifest(bucket,target) {
  const obj=await bucket.get(prefix(target)+"manifest.json");
  if (!obj || obj.size>1024*1024) throw Error("manifest missing");
  const m=await obj.json();
  if(m.revision!==target) throw Error("stored manifest target mismatch");
  await checked(bucket,m);
}
async function compareAndSwitch(db,expected,target) {
  revision(expected); revision(target);
  const result=await db.prepare("UPDATE editorial_release SET active_revision = ? WHERE site = ? AND active_revision = ?").bind(target,SITE,expected).run();
  if(result.meta?.changes!==1) throw Error("active revision changed; nothing switched");
  return {site:SITE,previous:expected,active:target};
}
export async function activate(env,expected,target) {
  await verifiedManifest(env.ARTICLE_BUCKET,target);
  return compareAndSwitch(env.ARTICLE_DB,expected,target);
}
export async function rollback(env,expected,prior) {
  return activate(env,expected,prior);
}
