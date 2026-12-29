"""Front cover and four course reading lists."""

from design import arrow, count, cover, crumb, icon, label, page, ribbon
from library import (
    DATE,
    chapters,
    chronology,
    courses,
    map_dialog,
    map_figure,
    references,
    refs,
    thumb,
    years,
)


def home_card(c):
    return f'''<a class="course-card" data-theme="{c["id"]}" href="{c["slug"]}/index.html">
    <div class="card-image">{cover(c, eager=True)}{ribbon(c)}</div>
    <div class="card-info"><h3>{c["name"]}</h3>
    <div class="card-bottom"><span class="period">{c["period"]}</span><span class="period-end">年</span><span class="divider"></span><span>{count(c)}</span>
    <span class="card-arrow">{icon("right", 21)}</span></div></div></a>'''


def home():
    cards = "".join(home_card(c) for c in courses)
    picks = ""
    for k, img in [("u4", 5), ("t2", 4), ("i1", 1), ("c4", 3)]:
        ch = chapters[k]
        c = courses[ch["course"]]
        picks += f'''<a href="{ch["href"]}#comic" class="pick" data-theme="{c["id"]}">{thumb(ch, n=img)}
        <div><small>{c["name"]}　 第{ch["number"]}章</small><h3>{ch["title"]}</h3><p>{ch["question"]}</p></div>{icon("chevron", 20)}</a>'''
    first = chapters["u1"]["href"]
    return page(
        "",
        f"""
    <section class="hero">
     <div class="hero-scene"><img src="assets/art/hero.webp" width="1942" height="809" alt="カメラを手に世界を見つめる記者。背後に各地の街並みと人々が重なる。" fetchpriority="high"></div>
     <div class="wide hero-inner">
      <h1><span class="kicker"><span>漫画で学ぶ</span><svg aria-hidden="true" width="25" height="28" viewBox="0 0 25 28"><path d="M2 16 5 0l5 1-5 16zM9 18 18 5l4 4-11 11zM13 23l11-5 1 5-12 3z"/></svg></span>
      <span class="title-1">現代につながる</span><span class="title-2">国際関係史<svg aria-hidden="true" viewBox="0 0 468 28" preserveAspectRatio="none">
       <path d="M2 15Q106 7 218 7L208 5Q311 3 462 7l-14 3 18 2-24 2 26 4Q251 13 159 21l26-4Q68 23 6 27l7-3-11-1 10-3L0 19z"/>
       <path d="M48 11Q166 1 372 3Q188 5 48 14zM10 14Q40 9 130 8L29 14Z"/></svg></span></h1>
      <p>いまの世界は、どう形づくられたのか。<br>歴史の転換点を、当時の人々の視点でたどる。</p>
      <div class="hero-action">{arrow("第1章から読む", first, "primary", "book")}
      <a class="quiet-link" href="#courses">コースを選ぶ {icon("down", 17)}</a></div>
     </div>
    </section>
    <section id="courses" class="wide course-section">
     <div class="section-head">{label("コース一覧", "COURSES")}
     <a class="head-link" href="comics.html">{icon("list", 18)}全{len(chapters)}章を見る{icon("chevron", 16)}</a></div>
     <div class="course-grid">{cards}</div>
    </section>
    <section class="home-picks"><div class="wide">
     <div class="section-head">{label("出来事から読む", "PICK UP")}<a class="head-link" href="atlas.html">{icon("map", 18)}年表と地図{icon("chevron", 16)}</a></div>
     <div class="pick-grid">{picks}</div>
    </div></section>
    <div class="wide home-resources">
     <a href="glossary.html">{icon("note", 31)}<div><h2>用語集</h2><p>「外交承認」や「経済制裁」を、具体例とともに。</p></div>{icon("right", 24)}</a>
     <a href="about.html">{icon("info", 31)}<div><h2>この教材について</h2><p>漫画と史実の読み分け方、参考にした資料。</p></div>{icon("right", 24)}</a>
    </div>""",
        home=True,
    )


def course(c):
    first = c["chapters"][0]
    listing = ""
    for ch in c["chapters"]:
        listing += f'''<li><a class="toc-link" href="{ch["slug"]}.html">
        <span class="toc-number">第<b>{ch["number"]}</b>章</span>
        {thumb(ch, "../")}<div class="toc-text"><span class="toc-year">{years(ch["span"])}</span><h3>{ch["title"]}</h3><p>{ch["question"]}</p></div>
        {icon("chevron", 20)}</a></li>'''
    n = c["number"]
    other = courses[n % len(courses)]
    overview = refs(c["pre"]) + refs(c["now"])
    return page(
        c["name"],
        f'''
    <div class="wide">{crumb([("コース一覧", "../index.html#courses"), (c["name"], "")], "../")}
    <article class="course-banner">
    <div class="course-copy"><div class="kicker-row">{ribbon(c)} <span>{c["period"]}年　／　{count(c)}</span></div>
    <h1>{c["name"]}</h1><h2>{c["focus"]}</h2><p>{c["intro"]}</p>
    <div class="course-actions">{arrow("順に学ぶ", "#begin", "primary", "book")}<a class="quiet-link" href="{first["slug"]}.html#comic">{icon("comic")}漫画から読む {icon("right", 16)}</a></div></div>
    <div class="banner-picture">{cover(c, "../", True)}</div></article>
    <nav class="quick-row" aria-label="コースの目次"><a href="#begin">前史</a><a href="#toc">本編の目次</a>
    <a href="#today">現代への接続</a><a href="../atlas.html#{c["slug"]}">{icon("map", 17)}年表と地図</a></nav>
    <div class="body-grid course-layout"><div>
     <section id="begin" class="lesson-block">{label("前史", "PROLOGUE")}<h2 class="article-title">{c["pretitle"]}</h2>{chronology(c, "pre")}</section>
     <section id="toc" class="lesson-block">{label("本編の目次", "CHAPTERS")}<ol class="chapter-toc">{listing}</ol></section>
     <section id="today" class="lesson-block">{label("現代への接続", "TODAY")}
     <h2 class="article-title">{c["nowtitle"]}</h2>
     <p class="as-of">{icon("calendar", 18)} 対象期間　{c["nowspan"]}<br>資料確認　{DATE}</p>
     {chronology(c, "now")}</section>
     {references(list(dict.fromkeys(overview)), "前史・現代への接続の出典")}
     <div class="next-course"><small>次のコース</small><a href="../{other["slug"]}/index.html">{other["name"]} {icon("right", 25)}</a></div>
    </div>
    <aside class="side"><div class="sticky-side">
     {map_figure(c, "../")}
     <div class="topic"><h2>{icon("comic", 19)}このコースの問い</h2><p>{c["question"]}</p></div>
     <a href="../index.html#courses" class="quiet-link">{icon("grid", 17)}ほかのコースを選ぶ {icon("right", 16)}</a>
    </div></aside></div></div>''',
        "../",
        "courses",
        c["id"],
        c["intro"],
        extra=map_dialog(),
    )
