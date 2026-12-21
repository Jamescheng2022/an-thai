import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {activate,rollback} from './stage_release.mjs';
const sha=x=>createHash('sha256').update(x).digest('hex');
const paths=['assets/images/insights/mock-hero.jpg','insights/index.html','insights/mock.html','sitemap.xml','th/insights/index.html','th/insights/mock.html','zh/insights/index.html','zh/insights/mock.html'].sort();
function fixture() {
 const objects=new Map();
 function make(n) {
  const blobs=paths.map(p=>Buffer.from(p+n));
  const files=Object.fromEntries(paths.map((p,i)=>[p,{bytes:blobs[i].length,sha256:sha(blobs[i])}]));
  const rev=sha(JSON.stringify(files));
  const pref='anthai/releases/'+rev+'/';
  paths.forEach((p,i)=>objects.set(pref+'files/'+p,blobs[i]));
  objects.set(pref+'manifest.json',Buffer.from(JSON.stringify({site:'anthai',revision:rev,files})));
  return rev;
 }
 const a=make(1),b=make(2);
 let active=a;
 const env={ARTICLE_BUCKET:{get:async k=>{const v=objects.get(k);return v?{size:v.length,json:async()=>JSON.parse(v),arrayBuffer:async()=>v}:null;}},
   ARTICLE_DB:{prepare(sql){assert.match(sql,/^UPDATE editorial_release SET active_revision/);return {bind(target,site,expected){assert.equal(site,'anthai');return {async run(){const c=active===expected;if(c)active=target;return {meta:{changes:+c}};}};}};}}};
 return {a,b,env,objects,active:()=>active};
}
test('verified second release switches then returns to exact first revision',async()=>{const f=fixture();await activate(f.env,f.a,f.b);assert.equal(f.active(),f.b);await rollback(f.env,f.b,f.a);assert.equal(f.active(),f.a);});
test('concurrent publisher cannot overwrite unexpected revision',async()=>{const f=fixture();await activate(f.env,f.a,f.b);await assert.rejects(activate(f.env,f.a,f.b),/active revision changed/);assert.equal(f.active(),f.b);});
test('altered or missing object does not publish',async()=>{const f=fixture();let k='anthai/releases/'+f.b+'/files/'+paths[1];const b=Buffer.from(f.objects.get(k));b[0]^=1;f.objects.set(k,b);await assert.rejects(activate(f.env,f.a,f.b),/missing or invalid/);assert.equal(f.active(),f.a);});
