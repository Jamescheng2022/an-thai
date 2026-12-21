import tempfile, unittest
from pathlib import Path
from package_release import LANG, pack, prev_files

def fixture(root, slug, previous=()):
    def w(rel,s):
        p=root/rel;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(s if isinstance(s,bytes) else s.encode())
    i=f"assets/images/insights/{slug}-hero.jpg"
    w(i,b"\xff\xd8\xfftest-fixture")
    locs=["/"]
    for lang in LANG:
        prefix=f"{lang}insights/"
        w(prefix+slug+".html",f'<html lang="{lang or "en"}"><img src="/{i}"></html>')
        links=[f"/{prefix}{x}.html" for x in (*previous,slug)]
        locs.extend(links)
        w(prefix+"index.html","".join(f'<a href="{x}">article</a>' for x in links))
    w("sitemap.xml","<urlset>"+''.join(f"<loc>https://an-thai.com{x}</loc>" for x in locs)+"</urlset>")
    w("index.html","not an article asset")
    return i

class Release(unittest.TestCase):
    def setUp(self):
        self.ctx=tempfile.TemporaryDirectory();self.addCleanup(self.ctx.cleanup)
        self.r=Path(self.ctx.name);self.src=self.r/'site';self.dest=self.r/'output';self.baseline=self.r/'origin.xml'
        self.baseline.write_text("<urlset><url><loc>https://an-thai.com/</loc></url></urlset>")
    def test_three_locales_scoped_and_idempotent(self):
        i=fixture(self.src,"first")
        v=pack(self.src,self.dest,"first",[i],self.baseline);d=self.dest/v
        self.assertEqual(v,pack(self.src,self.dest,"first",[i],self.baseline))
        x=prev_files(d)
        self.assertEqual(8,len(x))
        self.assertNotIn("index.html",x)
        self.assertTrue(all(f"{lang}insights/first.html" in x for lang in LANG))
    def test_two_releases_preserve_files_and_index(self):
        i=fixture(self.src,"first");v=pack(self.src,self.dest,"first",[i],self.baseline)
        p=self.dest/v
        j=fixture(self.src,"second")
        with self.assertRaisesRegex(ValueError,"previous article"):
            pack(self.src,self.dest,"second",[j],self.baseline,p)
        j=fixture(self.src,"second",("first",))
        v2=pack(self.src,self.dest,"second",[j],self.baseline,p)
        self.assertNotEqual(v,v2)
        self.assertIn('zh/insights/first.html',prev_files(self.dest/v2))
        self.assertNotIn('zh/insights/second.html',prev_files(p))
    def test_refuses_non_content_image_or_corrupt_source(self):
        i=fixture(self.src,"first")
        with self.assertRaisesRegex(ValueError,"outside article"):
            pack(self.src,self.dest,"first",["index.html"],self.baseline)
        (self.src/i).write_text("not an image")
        with self.assertRaisesRegex(ValueError,"signature"):
            pack(self.src,self.dest,"first",[i],self.baseline)
    def test_formal_sitemap_cannot_lose_service_page(self):
        i=fixture(self.src,"first")
        self.baseline.write_text("<urlset><url><loc>https://an-thai.com/services/</loc></url></urlset>")
        with self.assertRaisesRegex(ValueError,"drops existing formal URLs"):
            pack(self.src,self.dest,"first",[i],self.baseline)
        self.assertFalse(self.dest.exists())
    def test_missing_language_fails_before_writing(self):
        i=fixture(self.src,"first")
        (self.src/"th/insights/first.html").unlink()
        with self.assertRaisesRegex(ValueError,"missing or invalid"):
            pack(self.src,self.dest,"first",[i],self.baseline)
        self.assertFalse(self.dest.exists())

if __name__=="__main__": unittest.main()
