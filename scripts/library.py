"""Read our UTF-8 editorial files, check the data, and render shared learning material."""

import json
import re
import tomllib
from html import escape as esc
from pathlib import Path

from design import icon

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "assets"
OUT = ROOT / "public"
DATE = "2026年12月30日"
COURSES = ["russia-ukraine", "china-taiwan", "us-iran", "us-cuba"]


def rows(text, width):
    items = [line.split("|") for line in text.strip().splitlines() if line.strip()]
    for parts in items:
        if len(parts) != width or not all(parts):
            raise ValueError(parts)
    return items


def table(name, width):
    items = rows((CONTENT / name).read_text(encoding="utf-8"), width)
    result = {k: v for k, *v in items}
    if len(result) != len(items):
        raise ValueError("duplicate in " + name)
    return result


sources = table("sources.txt", 6)
terms = table("glossary.txt", 3)
geo = json.loads((CONTENT / "geography.json").read_text(encoding="utf-8"))
ref_pattern = re.compile(r"\[([A-Z][0-9][0-9])\]")
courses = []
chapters = {}


def refs(s):
    return list(dict.fromkeys(ref_pattern.findall(str(s))))


for ix, slug in enumerate(COURSES, 1):
    c = tomllib.loads((CONTENT / (slug + ".toml")).read_text(encoding="utf-8"))
    c.update(number=ix, slug=slug)
    c["sources"] = refs(c)
    assert not (set(c["sources"]) - sources.keys()), slug
    for k in ["pre", "now"]:
        c[k] = rows(c[k], 3)
    courses.append(c)
    for n, ch in enumerate(c["chapters"], 1):
        cid = ch["id"]
        assert cid not in chapters and cid.startswith(c["id"])
        ch.update(number=n, course=ix - 1, href=slug + "/" + ch["slug"] + ".html")
        ch["sources"] = refs(ch)
        ch["panels"] = rows(ch["panels"], 4)
        ch["events"] = rows(ch["events"], 3)
        ch["story"] = rows(ch["story"], 2)
        ch["terms"] = ch["terms"].split()
        ch["related"] = ch["related"].split()
        assert len(ch["panels"]) == 6 and len(ch["events"]) >= 3 and len(ch["story"]) >= 3
        assert not set(ch["terms"]) - terms.keys()
        assert ch["place"] in [p[0] for p in geo[c["id"]]["cities"]], (cid, ch["place"])
        chapters[cid] = ch
for cid, actor, direction, other, action, when, source in rows(
    (CONTENT / "relations.txt").read_text(encoding="utf-8"), 7
):
    assert direction in ("→", "↔") and source in chapters[cid]["sources"], (cid, source)
    chapters[cid].setdefault("relations", []).append((actor, direction, other, action, when, source))
for ch in chapters.values():
    assert len(ch["relations"]) >= 2, ch["id"]
    assert not set(ch["related"]) - chapters.keys()
assert len({ch["href"] for ch in chapters.values()}) == len(chapters)
assert set(terms) == {t for ch in chapters.values() for t in ch["terms"]}


def kana(t):
    return "".join(chr(ord(x) - 96) if "ァ" <= x <= "ヶ" else x for x in terms[t][0])


def cite(s):
    def mark(m):
        key = m.group(1)
        return f'<a class="ref" href="#ref-{key}" aria-label="出典 {key} の詳細" title="{esc(sources[key][1])}">[{key}]</a>'

    return ref_pattern.sub(mark, esc(s))


def references(keys, heading="出典・参考資料", anchor="references", opened=False):
    body = ""
    for k in keys:
        org, title, year, note, url = sources[k]
        body += f'''<li id="ref-{k}" tabindex="-1"><span class="ref-id">{k}</span>
        <div><a class="ref-title" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(title)} {icon("source", 15)}</a>
        <div class="publisher">{esc(org)} ・ {esc(year)}</div>
        <div class="source-detail">{esc(note)}</div></div></li>'''
    return f'''<details class="sources" id="{anchor}"{" open" if opened else ""}>
    <summary>{icon("paper")}<span>{esc(heading)}</span><small>{len(keys)}件</small>{icon("down")}</summary>
    <div class="ref-body"><p class="muted">各資料は{DATE}に確認。外部サイトを新しいタブで開きます。</p>
    <ol>{body}</ol></div></details>'''


def chronology(c, section):
    items = ""
    for date, title, p in c[section]:
        items += f'<section class="moment"><div class="when">{date}</div><h3>{title}</h3><p>{cite(p)}</p></section>'
    return f'<div class="moments">{items}</div>'


def years(span):
    return span if span.endswith("年代") else span + "年"


def break_date(date):
    """Keep a Japanese date unit together while allowing breaks between year, month and day."""
    return re.sub(
        r"\d+年(?:代)?|\d+[月日]|\d{4}〜",
        lambda m: '<span class="date-part">' + m[0] + "</span>",
        esc(date),
    )


def parallel(ch):
    col_a, col_b = ch["axes"].split("|")
    body = "".join(
        f'<tr><th scope="row">{break_date(date)}</th><td>{a}</td><td>{b}</td></tr>'
        for date, a, b in ch["events"]
    )
    return f"""<div class="table-box"><table class="parallel">
    <caption class="visually-hidden">{ch["title"]}の並行年表</caption>
    <thead><tr><th scope="col">時期</th><th scope="col">{col_a}</th><th scope="col">{col_b}</th></tr></thead>
    <tbody>{body}</tbody></table></div>"""


def map_figure(c, root="", ch=None):
    key = c["id"]
    g = geo[key]
    city = ch["place"] if ch else ""
    dates = ch["span"] if ch else c["period"]
    desc = "、".join(p[0] for p in g["cities"])
    dots = ""
    for name, x, y, dx, dy in g["cities"]:
        hot = name == city
        x2, y2 = x + dx, y + dy
        origin = "middle" if abs(dx) < 5 else ("end" if dx < 0 else "start")
        stem = f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}"/>' if abs(dx) > 18 or abs(dy) > 12 else ""
        dots += f'''<g class="{"focus-city" if hot else "city"}">{stem}
        <circle cx="{x}" cy="{y}" r="{9 if hot else 5.5}"/>
        <text text-anchor="{origin}" x="{x2}" y="{y2 + 7}">{name}</text></g>'''
    seas = "".join(
        f'<text x="{x}" y="{y}" text-anchor="middle" class="sea">{name}</text>'
        for name, x, y in g["seas"]
    )
    info = f"<span>{icon('pin', 15)}{city}</span>・" if city else ""
    art = f'''<div class="map-graphic" role="img" aria-label="{c["region"]}。{desc}の位置を示す地図。{"物語の舞台は" + city + "。" if city else ""}">
    <img src="{root}assets/maps/{key}.svg" alt="" width="680" height="442">
    <svg viewBox="0 0 680 442" aria-hidden="true" class="places">{seas}{dots}
    <g class="north" transform="translate(640,32)"><path d="M0 4 10 28 0 22 -10 28Z" fill="currentColor"/><text text-anchor="middle" y="0">N</text></g></svg></div>'''
    return f'''<figure class="map-box"><div class="map-line">{icon("map", 18)}<strong>{c["region"]}</strong>
    <button class="map-open js-only" aria-label="地図を拡大する" aria-haspopup="dialog">{icon("zoom", 18)}拡大</button></div>
    {art}<figcaption>{info}<bdi class="date-part">{years(dates)}</bdi>の舞台。地形は現在の概略。国境・支配域・領有権の主張は描いていません。<a href="{root}about.html#maps">地図の出典</a></figcaption></figure>'''


def map_dialog():
    return f"""<dialog class="map-viewer" id="big-map" aria-label="地図の拡大表示">
    <div class="dialog-head"><h2>地図</h2><button class="close" data-close aria-label="拡大を閉じる">{icon("close", 24)}</button></div>
    <div class="map-scroll" tabindex="0" role="region" aria-label="拡大地図。画面に収まらない場合は横にスクロールできます"></div><p></p></dialog>"""


def terms_box(ch):
    items = ""
    for name in ch["terms"]:
        reading, definition = terms[name]
        items += f"""<details class="term-item"><summary>{name}{icon("plus", 18)}</summary>
        <div><span>{reading}</span><p>{definition}</p><a href="../glossary.html#term-{name}">この用語が出る章 {icon("right", 15)}</a></div></details>"""
    return f'<div class="terms-box">{items}</div>'


def panel_image(ch, n=1, root=""):
    return f"{root}assets/panels/{ch['id']}-{n}.webp"


def thumb(ch, root="", n=1):
    return f'<img loading="lazy" width="619" height="410" src="{panel_image(ch, n, root)}" alt="">'


def chapter_link(ch, root="", short=False):
    c = courses[ch["course"]]
    name = f"{c['name']} ・ " if not short else ""
    return f'''<a class="chapter-link" href="{root}{ch["href"]}" data-theme="{c["id"]}">
    {thumb(ch, root)}<span><small>{name}第{ch["number"]}章</small><strong>{ch["title"]}</strong></span>{icon("chevron", 18)}</a>'''


def choose_course(active="", all_label="すべて"):
    base = f'<a href="#all" data-tab="all">{all_label}</a>' if all_label else ""
    tabs = "".join(
        f'<a href="#{c["slug"]}" data-tab="{c["slug"]}" data-theme="{c["id"]}"><i></i>{c["name"]}</a>'
        for c in courses
    )
    return (
        f'<nav class="course-switch" aria-label="コースを選択" data-default="{active}">{base}{tabs}</nav>'
    )


def related_pages(ch):
    return "".join(chapter_link(chapters[k], "../") for k in ch["related"])


def atlas_maps(c):
    """Compare the regional map with its extent on a world map."""
    key = c["id"]
    data = geo[key]["world"]
    x, y, width, height = data["box"]
    names = "と".join(label for label, *_ in data["cities"])
    cities = ""
    for label, cx, cy, dx, dy in data["cities"]:
        cities += f'''<g class="focus-city">
        <line x1="{cx}" y1="{cy}" x2="{cx + dx}" y2="{cy + dy}"/>
        <circle cx="{cx}" cy="{cy}" r="6.5"/>
        <text x="{cx + dx}" y="{cy + dy + 8}" text-anchor="{"start" if dx > 0 else "end"}">{label}</text></g>'''
    return f'''<div class="atlas-pair">
    <div class="map-choice js-only" role="group" aria-label="地図の範囲">
       <button type="button" aria-controls="local-{key}" aria-pressed="true">{icon("map", 17)}地域図</button>
       <button type="button" aria-controls="world-{key}" aria-pressed="false">{icon("globe", 17)}世界での位置</button>
    </div>
    <div id="local-{key}">{map_figure(c)}</div>
    <div id="world-{key}" class="map-overview">
    <figure class="map-box"><div class="map-line">{icon("globe", 18)}<strong>{names}</strong>
    <button class="map-open js-only" aria-label="世界地図を拡大する" aria-haspopup="dialog">{icon("zoom", 18)}拡大</button></div>
    <div class="map-graphic world-map" role="img" aria-label="{names}を示す世界地図。{c["region"]}の地域図の範囲を破線で囲んでいます。">
    <img src="assets/maps/world.svg" alt="" width="720" height="360">
    <svg viewBox="0 0 720 360" aria-hidden="true" class="places">
     <path d="M0 180H720 M0 60H720 M0 300H720 M0 120H720 M0 240H720 M120 0V360 M240 0V360 M360 0V360 M480 0V360 M600 0V360"
      stroke="#638394" opacity=".45" stroke-dasharray="3 5"/>
     <text x="18" y="204" class="sea">赤道</text>
     <rect x="{x}" y="{y}" width="{width}" height="{height}" fill="none" stroke="currentColor" stroke-width="2.5" stroke-dasharray="6 4"/>
     {cities}
    </svg></div>
    <figcaption><span>{names}の距離は<bdi class="date-part">約{data["kilometers"]:,.0f} km</bdi>。</span>破線の枠が地域図の範囲です。<bdi class="date-part">{c["period"]}年</bdi>の舞台を現在の海岸線で示しています。<a href="about.html#maps">地図の出典</a></figcaption>
    </figure></div></div>'''
