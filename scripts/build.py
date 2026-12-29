#!/usr/bin/env python3
"""Generate the entire site with Python >=3.11. No network or package installation."""

import json
import re
import shutil

from directory import about, atlas, comics, glossary
from library import ASSETS, DATE, OUT, chapters, courses, sources, terms, years
from reader import read
from start import course, home


def make_pages():
    pages = {
        "index.html": home(),
        "comics.html": comics(),
        "atlas.html": atlas(),
        "glossary.html": glossary(),
        "about.html": about(),
    }
    for c in courses:
        pages[c["slug"] + "/index.html"] = course(c)
        for ch in c["chapters"]:
            pages[ch["href"]] = read(ch)
    return pages


def index_data():
    data = []

    def entry(k, title, note, url, words):
        data.append([k, title, note, url, re.sub(r"\[[A-Z]\d\d\]", "", words)])

    for c in courses:
        path = c["slug"] + "/index.html"
        entry("コース", c["name"], c["focus"], path, " ".join((c["period"], c["intro"], c["region"])))
        for label, k, point in [("前史", "pre", "begin"), ("現代への接続", "now", "today")]:
            entry(
                label, c[k + "title"], c["name"], path + "#" + point, " ".join(" ".join(r) for r in c[k])
            )
        for ch in c["chapters"]:
            context = " ".join(
                " ".join(row) for k in ["panels", "events", "story", "relations"] for row in ch[k]
            )
            info = " ".join(
                [
                    ch["question"],
                    ch["place"],
                    ch["setting"],
                    ch["politics"],
                    ch["comic_title"],
                    ch["takeaway"],
                    *ch["terms"],
                ]
            )
            entry(
                "漫画",
                ch["title"],
                f"{c['name']}　第{ch['number']}章　{years(ch['span'])}",
                ch["href"],
                info + " " + context,
            )
    for name, (kana, text) in terms.items():
        entry("用語", name, kana, "glossary.html#term-" + name, text)
    return (
        "window.studyIndex="
        + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003C")
        + ";\n"
    )


def build():
    pages = make_pages()
    missing = []
    for key in chapters:
        for i in range(1, 7):
            path = ASSETS / "panels" / f"{key}-{i}.webp"
            if not path.exists():
                missing.append(path.name)
    for path in ["style.css", "site.js", "fonts/japanese.woff2"]:
        if not (ASSETS / path).is_file():
            missing.append(path)
    if missing:
        raise SystemExit("Missing assets: " + ", ".join(missing))
    OUT.mkdir(exist_ok=True)
    for url, markup in pages.items():
        dest = OUT / url
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_text(markup + "\n", encoding="utf-8")
    shutil.copytree(ASSETS, OUT / "assets", dirs_exist_ok=True)
    (OUT / "assets/search-index.js").write_text(index_data(), encoding="utf-8")
    (OUT / ".nojekyll").touch()
    print(
        f"{len(pages)} pages / {len(chapters)} chapters / {len(terms)} terms / {len(sources)} sources ({DATE})"
    )


if __name__ == "__main__":
    build()
