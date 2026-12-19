import assert from "node:assert/strict";
import worker from "./insights-preview.mjs";

const revision = "0".repeat(64);
const hash = "1".repeat(64);
const files = { "insights/test.html": { sha256: hash, bytes: 3 } };
const prefix = "anthai/releases/" + revision + "/";
let active = revision;
const token = "synthetic-test-token-not-for-live-access";
const env = {
  PREVIEW_TOKEN: token, PREVIEW_HOST: "test.invalid", ORIGIN: "https://origin.invalid",
  DB: { prepare(sql) {
    assert.match(sql, /SELECT active_revision/);
    return { bind(site) {
      assert.equal(site, "anthai");
      return { async first() { return { active_revision: active }; } };
    } };
  } },
  ASSETS: { async get(key) {
    if (key === prefix + "manifest.json")
      return { size: 200, async json() { return { revision, site: "anthai", files }; } };
    if (key === prefix + "files/insights/test.html")
      return { size: 3, customMetadata: { sha256: hash }, body: "yes" };
    throw new Error("Unexpected object request: " + key);
  } },
};

const forwarded = [];
globalThis.fetch = async (url, init) => {
  forwarded.push([url.href, init]);
  return new Response("baseline", { headers: { "Set-Cookie": "test=x" } });
};
const req = (path, init = {}) => new Request("https://test.invalid" + path, {...init,headers:{...init.headers,Authorization:"Bearer " + token}});
let denied = await worker.fetch(new Request("https://test.invalid/insights/test.html"), env);
assert.equal(denied.status, 401);
denied = await worker.fetch(new Request("https://test.invalid/insights/test.html",{headers:{Authorization:"Bearer "+"b".repeat(32)}}), env);
assert.equal(denied.status, 401);
let r = await worker.fetch(req("/insights/test.html"), env);
assert.equal(r.status, 200);
assert.equal(await r.text(), "yes");
assert.match(r.headers.get("x-robots-tag"), /noindex/);

r = await worker.fetch(req("/insights/test.html", { method: "HEAD" }), env);
assert.equal(r.status, 200);
assert.equal(await r.text(), "");

r = await worker.fetch(req("/contact.html?a=b", { headers: { Authorization: "private", Cookie: "private" } }), env);
assert.equal(await r.text(), "baseline");
assert.equal(r.headers.get("Set-Cookie"), null);
assert.equal(forwarded[0][0], "https://origin.invalid/contact.html?a=b");
assert.deepEqual(Object.keys(forwarded[0][1].headers), ["Accept"]);

r = await worker.fetch(req("/insights/test.html", { method: "POST" }), env);
assert.equal(r.status, 405);
r = await worker.fetch(new Request("https://another.invalid/insights/test.html"), env);
assert.equal(r.status, 404);

files["insights/test.html"].bytes = 400;
r = await worker.fetch(req("/insights/test.html"), env);
assert.equal(r.status, 503);

active = null;
r = await worker.fetch(req("/insights/test.html"), env);
assert.equal(await r.text(), "baseline");
console.log("PASS: article, HEAD, noindex, fixed origin, method/host restrictions, invalid object, rollback");
