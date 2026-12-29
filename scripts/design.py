"""Shared HTML and drawings for 静的サイト「歴史の交差点」."""

from html import escape as esc

ICONS = {
    "book": "M12 6.5C9 4 5 4 2 4.5v14C6 18 9 18 12 20c3-2 6-2 10-1.5v-14C19 4 15 4 12 6.5ZM12 6.5V20",
    "shelf": "M3 4h4.5v16H3zM3 8h4.5M11 4v16m3-15 4-1 4 15-4 1z",
    "calendar": "M5 5h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM7 3v4m10-4v4M3 10h18M7 14h2m3 0h2m-7 3h2",
    "grid": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    "search": "M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0ZM16.2 16.2l5 5",
    "map": "m2.5 5.5 6-2.5 7 2.5 6-2.5v15.5l-6 2.5-7-2.5-6 2.5zM8.5 3v15.5m7-13V21",
    "note": "M6.5 3h13v18h-13a2.5 2.5 0 0 1-2.5-2.5v-13A2.5 2.5 0 0 1 6.5 3ZM4 18.5A2.5 2.5 0 0 1 6.5 16h13M8 7h7M8 10h4",
    "info": "M21.2 12A9.2 9.2 0 1 1 2.8 12a9.2 9.2 0 1 1 18.4 0ZM12 11v6m0-10v.7",
    "comic": "M21.5 11a9.5 8.5 0 0 1-11.9 8.2L4 21l1.3-4A9.5 8.5 0 1 1 21.5 11ZM8 11h.1m3.9 0h.1m3.9 0h.1",
    "timeline": "M6 3v18M13 5h8M13 12h6m-6 7h8M4 5h4M4 12h4M4 19h4",
    "list": "M8 5h13M8 12h13M8 19h13M3 5h.25M3 12h.25M3 19h.25",
    "globe": "M21.2 12A9.2 9.2 0 1 1 2.8 12a9.2 9.2 0 1 1 18.4 0ZM16 12a4 9 0 1 1-8 0 4 9 0 1 1 8 0ZM3 10h18M3 14h18",
    "right": "M3 12h17m-7-7 7 7-7 7",
    "chevron": "m9 5 7 7-7 7",
    "left": "M21 12H4m7-7-7 7 7 7",
    "up": "M12 21V3m-7 7 7-7 7 7",
    "down": "m5 9 7 7 7-7",
    "close": "M5 5l14 14M19 5 5 19",
    "menu": "M3 5h18M3 12h18M3 19h18",
    "pin": "M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 0 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z",
    "zoom": "M17.5 10a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0ZM16 16l5 5M6.5 10h7M10 6.5v7",
    "text": "M4 8V5h16v3M12 5v14m-4 0h8",
    "source": "M14 3h7v7m0-7L10 14M9 5H4v15h15v-5",
    "paper": "M5 2.5h9l5 5v14H5zM14 3v5h5M9 12h6m-6 4h5",
    "plus": "M5 12h14M12 5v14",
    "flag": "M5 21V4c6-4 9 4 16 0v10c-6 4-11-4-16 0",
    "expand": "M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6",
}


def icon(name, size=20):
    return (
        f'<svg class="icon icon-{name}" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" '
        f'stroke-linecap="round" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'
    )


def label(title, english="", kind="h2", extra=""):
    sub = f'<span class="eyebrow" aria-hidden="true" lang="en">{english}</span>' if english else ""
    return f'<{kind} class="label {extra}"><span class="slashes" aria-hidden="true"></span><span>{title}</span>{sub}</{kind}>'


def brand(path):
    return f'<a class="brand" href="{path}index.html" aria-label="歴史の交差点 ホーム"><img alt="" width="46" height="44" src="{path}assets/mark.svg"><span>歴史の交差点</span></a>'


NAV = [
    ("courses", "コース一覧", "grid", "index.html#courses"),
    ("comics", "漫画一覧", "book", "comics.html"),
    ("atlas", "年表と地図", "map", "atlas.html"),
    ("words", "用語集", "note", "glossary.html"),
    ("about", "この教材について", "info", "about.html"),
]


def page(title, body, path="", active="", theme="u", description="", home=False, extra=""):
    links = ""
    for key, text, ic, url in NAV:
        current = ' aria-current="page"' if active == key else ""
        href = "#courses" if home and key == "courses" else path + url
        links += f'<a href="{href}"{current}>{icon(ic, 18)}{text}</a>'
    logo = brand(path)
    fulltitle = (
        (title + " ｜ 歴史の交差点")
        if not home
        else "漫画で学ぶ 現代につながる国際関係史 ｜ 歴史の交差点"
    )
    desc = (
        description
        or "ロシアとウクライナ、中国と台湾、アメリカとイラン、アメリカとキューバ。4つの国際関係の歴史を漫画と地図、年表から学べます。"
    )
    pre = (
        '<link rel="preload" href="assets/art/hero.webp" as="image" fetchpriority="high">' if home else ""
    )
    return f'''<!doctype html>
<html lang="ja" class="no-js" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(fulltitle)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#fffcf5">
<meta name="referrer" content="no-referrer">
<link rel="icon" href="{path}assets/mark.svg" type="image/svg+xml">
<link rel="preload" href="{path}assets/fonts/japanese.woff2" as="font" type="font/woff2" crossorigin>
{pre}
<link rel="stylesheet" href="{path}assets/style.css">
<script>document.documentElement.className='js'</script>
<script defer src="{path}assets/search-index.js"></script>
<script defer src="{path}assets/site.js"></script>
</head>
<body data-root="{path}" data-theme="{theme}" class="{"home" if home else "inside"}">
<a class="skip" href="#main">本文へ移動</a>
<header class="masthead"><div class="wide topbar">
{logo}
<nav aria-label="メインメニュー" class="desktop-links">{links}</nav>
<div class="toolset">
<button class="search-open js-only" aria-label="教材内を検索" aria-haspopup="dialog">{icon("search", 23)}</button>
<details class="hamburger"><summary aria-label="メニュー">{icon("menu", 25)}{icon("close", 25)}</summary>
<nav aria-label="モバイルメニュー">{links}</nav></details>
</div></div></header>
<main id="main">{body}</main>
<footer><div class="wide">
<div class="footer-top">{logo}<nav aria-label="フッターメニュー">{links}</nav><a class="backtop" href="#top" aria-label="ページ上部へ">{icon("up", 21)}</a></div>
<div class="fineprint"><span>漫画で学ぶ 現代につながる国際関係史</span><a href="{path}about.html#references">出典・制作について {icon("right", 15)}</a></div>
</div></footer>
<dialog id="finder" aria-labelledby="searchTitle" class="finder">
 <div class="dialog-head"><h2 id="searchTitle">{icon("search", 23)}教材内を検索</h2><button class="close" data-close aria-label="検索を閉じる">{icon("close", 24)}</button></div>
 <div class="finder-body"><label class="visually-hidden" for="searchBox">国名・年・出来事・用語を入力</label><input type="search" id="searchBox" placeholder="国名、年、出来事、用語で検索" autocomplete="off" autofocus>
 <p class="search-status" role="status"></p><div class="search-results"></div></div>
</dialog>
{extra}
</body></html>'''


def crumb(parts, root=""):
    links = f'<a href="{root}index.html">ホーム</a>'
    for name, href in parts:
        links += icon("chevron", 13) + (
            f'<a href="{href}">{name}</a>' if href else f'<span aria-current="page">{name}</span>'
        )
    return f'<nav aria-label="パンくず" class="crumb">{links}</nav>'


def arrow(text, href, kind="primary", ic=""):
    start = icon(ic, 21) if ic else ""
    return f'<a class="button {kind}" href="{href}">{start}{text}{icon("right", 20)}</a>'


def cover(c, root="", eager=False):
    loading = "eager" if eager else "lazy"
    return f'<img class="cover" width="832" height="466" loading="{loading}" src="{root}assets/art/cover-{c["number"]}.webp" alt="{c["cover"]}">'


def ribbon(c):
    return f'<span class="ribbon" lang="en">COURSE <b>{c["number"]:02}</b></span>'


def count(c):
    return f"全{len(c['chapters'])}章"
