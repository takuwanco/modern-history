#!/usr/bin/env python3
"""Offline preflight of the actual public tree, including fragments and search results."""

from __future__ import annotations

import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

from library import OUT, chapters, courses, panel_image, refs, sources, terms


class Page(HTMLParser):
    def __init__(self, path, root):
        super().__init__()
        self.path = path.relative_to(root)
        self.links = []
        self.panel_images = []
        self.panel_links = []
        self.ids = set()
        self.labels = set()
        self.counts = Counter()
        self.classes = Counter()
        self.feed(path.read_text(encoding="utf-8"))
        self.close()
        for tag in ("html", "body", "main", "h1", "title"):
            if self.counts[tag] != 1:
                self.error(f"expected one <{tag}>")
        if self.labels - self.ids:
            self.error(f"unresolved control labels {self.labels - self.ids}")

    def error(self, message):
        raise ValueError(f"{self.path}:{self.getpos()[0]} {message}")

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.counts[tag] += 1
        self.classes.update(attrs.get("class", "").split())
        if tag == "html" and attrs.get("lang") != "ja":
            self.error("missing page language")
        if "id" in attrs:
            key = attrs["id"]
            if not key or key in self.ids:
                self.error(f"invalid or duplicate id {key}")
            self.ids.add(key)
        for key in ("for", "aria-controls", "aria-labelledby"):
            self.labels.update(attrs.get(key, "").split())
        if tag == "img" and not {"alt", "height", "width", "src"} <= attrs.keys():
            self.error("image missing alt, src or dimensions")
        if tag == "a" and "href" not in attrs:
            self.error("link has no destination")
        if tag == "a" and "panel-art" in attrs.get("class", "").split():
            self.panel_links.append(attrs["href"])
        # Thumbnails and the initially hidden dialog use empty alternative text.
        if tag == "img" and attrs["src"].startswith("../assets/panels/") and attrs["alt"]:
            self.panel_images.append((attrs["src"], attrs["alt"]))
        for key in ("href", "src"):
            if key in attrs:
                self.links.append((attrs[key], tag))
        if attrs.get("target") == "_blank":
            if not {"noopener", "noreferrer"} <= set(attrs.get("rel", "").split()):
                self.error("unprotected new tab")


def check_bundle(root: Path):
    """Check the built bundle and return link statistics."""

    def files(mask):
        return {p.relative_to(root).as_posix() for p in root.rglob(mask)}

    expected = {"index.html", "about.html", "comics.html", "glossary.html", "atlas.html"}
    expected.update(c["slug"] + "/index.html" for c in courses)
    expected.update(ch["href"] for ch in chapters.values())
    pages = files("*.html")
    if pages != expected:
        raise ValueError(f"unexpected or missing pages: {pages ^ expected}")
    if not (root / ".nojekyll").is_file():
        raise ValueError("Missing .nojekyll")
    for path in root.rglob("*"):
        if path.is_symlink() or path.is_file() and path.name != ".nojekyll" and not path.stat().st_size:
            raise ValueError(f"symlink or empty file: {path}")
    parsed = {(root / p).resolve(): Page(root / p, root) for p in sorted(pages)}
    references = set()
    backlinks = set()
    resources = set()
    n_links = 0

    def resolve(path, url, tag):
        nonlocal n_links
        n_links += 1
        target = urlsplit(url)
        if not url or target.scheme or target.netloc or target.query or url.startswith("/"):
            if tag == "a" and target.scheme == "https" and target.netloc:
                references.add(url)
                return
            raise ValueError(f"{path}: invalid, absolute or off-site resource {url!r}")
        dest = (path.parent / unquote(target.path)).resolve() if target.path else path
        if not dest.is_relative_to(root) or not dest.is_file():
            raise ValueError(f"{path}: missing local file for {url}")
        if target.fragment and (dest not in parsed or unquote(target.fragment) not in parsed[dest].ids):
            raise ValueError(f"{path}: fragment missing in {url}")
        if tag == "a" and path != dest:
            backlinks.add(dest)
        resources.add(dest)

    for path, page in parsed.items():
        for url, tag in page.links:
            resolve(path, url, tag)
    if parsed.keys() - backlinks:
        raise ValueError(f"unreachable pages {parsed.keys() - backlinks}")

    expected_references = {s[-1] for s in sources.values()}
    if references != expected_references:
        raise ValueError(f"source list differs from links: {references ^ expected_references}")
    for ch in chapters.values():
        page = parsed[root / ch["href"]]
        ids = {"comic", "timeline", "relations", "story", "terms", "summary", "references", "related"}
        if ids - page.ids:
            page.error(f"sections missing: {ids - page.ids}")
        if page.classes["panel"] != len(ch["panels"]) or page.classes["flow"] != len(ch["relations"]):
            page.error("missing illustrations or relationship diagram")
        expected_panels = [
            (panel_image(ch, i, "../"), panel[3]) for i, panel in enumerate(ch["panels"], 1)
        ]
        if page.panel_images != expected_panels or page.panel_links != [p[0] for p in expected_panels]:
            page.error("panel order, description or enlargement link differs from the manuscript")
        if not refs(ch["basis"]) or any(not refs(body) for _, body in ch["story"]):
            page.error("comic background or story paragraph missing a source")
        if not all("ref-" + key in page.ids for key in ch["sources"]):
            page.error("source list incomplete")
    art = {f"assets/panels/{key}-{i}.webp" for key in chapters for i in range(1, 7)}
    actual = {p for p in files("*.webp") if p.startswith("assets/panels/")}
    if actual != art or not all(root / p in resources for p in art):
        raise ValueError(f"panel mismatch {art ^ actual}")
    for path in root.rglob("*.webp"):
        data = path.read_bytes()
        if (
            data[:4] != b"RIFF"
            or data[8:12] != b"WEBP"
            or int.from_bytes(data[4:8], "little") + 8 != len(data)
        ):
            raise ValueError(f"broken WebP: {path}")
    for path in root.rglob("*.svg"):
        ElementTree.parse(path)
    for path in root.rglob("*.css"):
        for uri in re.findall(r"""url\(\s*["']?([^"')\s]+)""", path.read_text(encoding="utf-8")):
            resolve(path, uri, "CSS")

    code = (root / "assets/site.js").read_text(encoding="utf-8")
    if re.search(
        r"\b(localStorage|sessionStorage|indexedDB|sendBeacon|XMLHttpRequest|fetch|cookie)\b", code
    ):
        raise ValueError("unexpected browser storage or API call")
    index = (root / "assets/search-index.js").read_text(encoding="utf-8").strip()
    items = json.loads(index.removeprefix("window.studyIndex=").removesuffix(";"))
    if len(items) != len(chapters) + 3 * len(courses) + len(terms):
        raise ValueError("incomplete search index")
    for _, _, _, url, _ in items:
        resolve(root / "index.html", url, "search")
    print(
        f"Checked {len(parsed)} pages, {len(art)} panels, {len(items)} search entries, "
        f"{n_links} links/resource references and {len(references)} source URLs (offline)."
    )


if __name__ == "__main__":
    check_bundle(OUT.resolve())
