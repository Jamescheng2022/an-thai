"""Assemble one immutable, article-only An-Thai release; no network or deploy."""
from argparse import ArgumentParser
from hashlib import sha256
import json, re, shutil, tempfile
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

LANG = ("", "zh/", "th/")
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
IMAGE = re.compile(rf"assets/images/insights/{SLUG}[.](?:webp|avif|jpg|jpeg|png)\Z")
PAGE = re.compile(rf"(?:zh/|th/)?insights/{SLUG}[.]html\Z")
INDEX = {f"{lang}insights/index.html" for lang in LANG}
ALLOWED = lambda s: s in INDEX or s == "sitemap.xml" or bool(PAGE.fullmatch(s) or IMAGE.fullmatch(s))

def digest(data):
    return sha256(data).hexdigest()

def safe_bytes(root, rel):
    path = root / rel
    if not path.resolve().is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"missing or invalid file: {rel}")
    if not 0 < path.stat().st_size <= 8 * 1024 * 1024:
        raise ValueError(f"invalid size: {rel}")
    return path.read_bytes()

def meta(blob):
    return {"bytes":len(blob), "sha256":digest(blob)}

def jsonbytes(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode()

def prev_files(prior):
    if prior is None:
        return {}
    manifest = json.loads(safe_bytes(prior, "manifest.json"))
    entries = manifest["files"]
    if manifest.get("site") != "anthai" or manifest.get("revision") != digest(jsonbytes(entries)):
        raise ValueError("prior manifest not a verified editorial-v2 release")
    output = {}
    for key, ent in entries.items():
        if not ALLOWED(key):
            raise ValueError(f"prior release includes forbidden path: {key}")
        blob = safe_bytes(prior, "files/" + key)
        if ent != meta(blob):
            raise ValueError(f"prior release checksum mismatch: {key}")
        output[key] = blob
    return output

def sitemap_locations(blob):
    root = ET.fromstring(blob)
    if root.tag.rsplit("}", 1)[-1] != "urlset":
        raise ValueError("expected a complete urlset sitemap")
    locs = {n.text.strip() for n in root.iter() if n.tag.rsplit("}", 1)[-1] == "loc" and n.text}
    if not locs or any(urlsplit(u).scheme != "https" or urlsplit(u).netloc not in {"an-thai.com", "www.an-thai.com"} for u in locs):
        raise ValueError("sitemap contains missing or non-An-Thai URLs")
    return locs

def pack(build, target, slug, images, origin_sitemap, prior=None):
    if not re.fullmatch(SLUG, slug) or slug == "index":
        raise ValueError("invalid slug")
    if not images or len(images) != len(set(images)):
        raise ValueError("provide distinct article images")
    data = prev_files(prior)
    for key in images:
        if not IMAGE.fullmatch(key) or not Path(key).name.startswith(slug + "-"):
            raise ValueError(f"image outside article: {key}")
        raw = safe_bytes(build, key)
        ext = Path(key).suffix
        valid = {".jpg":raw.startswith(b"\xff\xd8\xff"),".jpeg":raw.startswith(b"\xff\xd8\xff"),".png":raw.startswith(b"\x89PNG\r\n\x1a\n"),".webp":raw.startswith(b"RIFF") and raw[8:12]==b"WEBP",".avif":raw[4:8]==b"ftyp" and raw[8:12] in (b"avif",b"avis")}
        if not valid[ext]:
            raise ValueError(f"invalid image byte signature: {key}")
        if key in data and data[key] != raw:
            raise ValueError(f"immutable image collision, use a new filename: {key}")
        data[key] = raw
    prior_pages = {key for key in data if key not in INDEX and PAGE.fullmatch(key)}
    for lang in LANG:
        prefix = f"{lang}insights/"
        key = prefix + slug + ".html"
        page = safe_bytes(build, key)
        idx = safe_bytes(build, prefix + "index.html")
        if f'/{key}'.encode() not in idx:
            raise ValueError(f"article missing from index: {prefix}")
        for old in prior_pages:
            if old.startswith(prefix) and ("/" + old).encode() not in idx:
                raise ValueError(f"previous article missing from index: {old}")
        if not all(("/" + img).encode() in page for img in images):
            raise ValueError(f"article missing a media reference: {key}")
        data[key], data[prefix + "index.html"] = page, idx
    sitemap = safe_bytes(build, "sitemap.xml")
    locs = sitemap_locations(sitemap)
    if not sitemap_locations(origin_sitemap.read_bytes()).issubset(locs):
        raise ValueError("sitemap drops existing formal URLs")
    if not all("https://an-thai.com/" + lang + "insights/" + slug + ".html" in locs for lang in LANG):
        raise ValueError("sitemap missing a language version")
    if not all(("/" + key).encode() in sitemap for key in prior_pages):
        raise ValueError("sitemap drops a previous article")
    data["sitemap.xml"] = sitemap
    files = {key:meta(blob) for key,blob in data.items()}
    revision = digest(jsonbytes(files))
    manifest = {"site":"anthai","revision":revision,"files":files}
    target.mkdir(parents=True, exist_ok=True)
    destination = target / revision
    if destination.exists():
        if prev_files(destination) != data:
            raise ValueError("existing release checksum mismatch")
        return revision
    tmp = Path(tempfile.mkdtemp(dir=target, prefix=".pack-"))
    try:
        for rel, blob in data.items():
            p = tmp / "files" / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(blob)
        (tmp / "manifest.json").write_bytes(jsonbytes(manifest))
        tmp.rename(destination)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    return revision

if __name__ == "__main__":
    cli = ArgumentParser()
    cli.add_argument("build",type=Path)
    cli.add_argument("target",type=Path)
    cli.add_argument("slug")
    cli.add_argument("--image",action="append",required=True)
    cli.add_argument("--prior",type=Path)
    cli.add_argument("--origin-sitemap",type=Path,required=True)
    p = cli.parse_args()
    print(pack(p.build,p.target,p.slug,p.image,p.origin_sitemap,p.prior))
