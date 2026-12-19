#!/usr/bin/env python3
"""Pack only the An-Thai editorial overlay from baseline and candidate production builds."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import xml.etree.ElementTree as ET

PAGES = {
    "index.html", "zh/index.html", "th/index.html",
    "insights/index.html", "zh/insights/index.html", "th/insights/index.html",
    "sitemap.xml", "llms.txt",
}
ARTICLE = re.compile(r"insights/[a-z0-9]+(?:-[a-z0-9]+)*\.html")
IMAGE = re.compile(r"assets/images/insights/[a-z0-9]+(?:-[a-z0-9]+)*\.(avif|webp|jpe?g|png)")
ORIGIN = "https://an-thai.com/"

def candidates(root):
    selected = {}
    for path in root.rglob("*"):
        key = path.relative_to(root).as_posix()
        if key not in PAGES and not ARTICLE.fullmatch(key) and not IMAGE.fullmatch(key):
            continue
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
            raise ValueError(f"Unsafe output: {key}")
        selected[key] = path
    if missing := PAGES - set(selected):
        raise ValueError(f"Compiler outputs missing: {sorted(missing)}")
    return selected

def digest(path):
    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError(f"Output too large: {path.name}")
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size}

class ImageRefs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag in {"img", "source"}:
            self.paths.add(values.get("src", ""))
            self.paths.update(x.strip().split()[0] for x in values.get("srcset", "").split(",") if x.strip())
        if tag == "meta" and (values.get("property") == "og:image" or values.get("name") == "twitter:image"):
            self.paths.add(values.get("content", ""))

def assert_images(html, baseline, candidate, files):
    from urllib.parse import urljoin, urlsplit
    parser = ImageRefs()
    parser.feed(html)
    for value in parser.paths:
        if not value:
            continue
        url = urlsplit(urljoin(ORIGIN + "insights/", value))
        if url.netloc != "an-thai.com":
            continue
        key = url.path.lstrip("/")
        if key.startswith("assets/"):
            before, after = baseline / key, candidate / key
            if not after.is_file() or not after.resolve().is_relative_to(candidate):
                raise ValueError(f"Referenced asset missing: /{key}")
            if key not in files and (not before.is_file() or digest(before) != digest(after)):
                raise ValueError(f"New or changed image outside R2 overlay allowlist: /{key}")

def pack(baseline, dist, output):
    if output.exists():
        raise ValueError("Output must not already exist")
    old, current = candidates(baseline), candidates(dist)
    for key in old:
        if ARTICLE.fullmatch(key) and key not in current:
            raise ValueError(f"Existing URL removed: /{key}")
    if (dist / "drafts").exists():
        raise ValueError("Compiler candidate unexpectedly contains drafts")
    sitemap = ET.parse(current["sitemap.xml"])
    urls = {node.text for node in sitemap.iter() if node.tag.endswith("}loc")}
    files, sources = {}, {}
    for key, path in sorted(current.items()):
        if ARTICLE.fullmatch(key) and key != "insights/index.html":
            is_new = key not in old
            if ORIGIN + key not in urls:
                if is_new:
                    raise ValueError(f"New article missing from sitemap: /{key}")
                continue  # Legacy unindexed generated output stays on the original host.
            html = path.read_text(encoding="utf-8")
            if f'rel="canonical" href="{ORIGIN}{key}"' not in html:
                raise ValueError(f"Wrong canonical URL: /{key}")
        if IMAGE.fullmatch(key) and key in old and digest(old[key]) == digest(path):
            continue  # Existing assets stay at origin.
        files[key] = digest(path)
        sources[key] = path
    for key, source in sources.items():
        if key.endswith(".html"):
            assert_images(source.read_text(encoding="utf-8"), baseline, dist, files)
    payload = json.dumps({"site":"anthai","files":files}, sort_keys=True, separators=(",",":"))
    revision = hashlib.sha256(payload.encode()).hexdigest()
    bundle = output / "anthai" / "releases" / revision
    for key, source in sources.items():
        copy_to = bundle / "files" / key
        copy_to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, copy_to)
    (bundle / "manifest.json").write_text(json.dumps({"site":"anthai","revision":revision,"files":files}, sort_keys=True, separators=(",",":")), encoding="utf-8")
    return revision, len(files)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for option in ("baseline", "dist", "out"):
        p.add_argument("--" + option, type=lambda value: Path(value).resolve(), required=True)
    a = p.parse_args()
    revision, count = pack(a.baseline, a.dist, a.out)
    print(f"{revision} {count} files")
