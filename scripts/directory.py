"""Chapter list, four parallel timelines, glossary and method notes."""

from design import crumb, icon, label, page, ribbon
from library import (
    DATE,
    atlas_maps,
    break_date,
    chapters,
    choose_course,
    courses,
    kana,
    map_dialog,
    references,
    refs,
    sources,
    terms,
    thumb,
    years,
)


def head(title, sub, desc):
    return f"""{crumb([(title, "")])}<div class="directory-head">
    {label(title, sub, "h1")}<p>{desc}</p></div>"""


def comics():
    groups = ""
    for c in courses:
        group = ""
        for ch in c["chapters"]:
            group += f'''<a class="comic-link" href="{ch["href"]}#comic">
            <div>{thumb(ch)}<span>第{ch["number"]}章</span></div>
            <span class="toc-year">{years(ch["span"])}</span><h3>{ch["title"]}</h3>
            <span class="episode-name">{icon("comic", 17)}{ch["comic_title"]}</span></a>'''
        groups += f'''<section data-group="{c["slug"]}" id="{c["slug"]}" class="catalog" data-theme="{c["id"]}">
        <div class="catalog-head"><h2>{c["name"]}</h2><a class="head-link" href="{c["slug"]}/index.html">前史と目次 {icon("right", 17)}</a></div>
        <div class="comic-grid">{group}</div></section>'''
    return page(
        "漫画一覧",
        f"""<div class="wide directory" id="all">
    {head("漫画一覧", "COMICS", f"全{len(chapters)}章、各6コマ。興味のある出来事から読み始められます。")}
    {choose_course("all", "すべての章")}{groups}</div>""",
        active="comics",
    )


def atlas():
    groups = ""
    for c in courses:

        def intro(kind, url):
            return "".join(
                f'<li class="outside"><a href="{url}"><span>{break_date(date)}</span><div>{t}</div>{icon("chevron", 15)}</a></li>'
                for date, t, _ in c[kind]
            )

        url = c["slug"] + "/index.html"
        topics = ""
        for ch in c["chapters"]:
            events = "".join(
                f'<li><a href="{ch["href"]}#timeline"><span>{break_date(when)}</span><div>{a}<small>{b}</small></div>{icon("chevron", 15)}</a></li>'
                for when, a, b in ch["events"]
            )
            topics += f'''<section class="atlas-chapter"><h3><a href="{ch["href"]}"><b>第{ch["number"]}章</b>{ch["title"]}</a></h3><ul>{events}</ul></section>'''
        map_note = (
            '<a class="subtle-link case-link" href="russia-ukraine/crimea-and-donbas.html#boundaries">2014年のクリミアの地図を読む '
            + icon("right", 16)
            + "</a>"
            if c["id"] == "u"
            else ""
        )
        groups += f'''<section data-group="{c["slug"]}" id="{c["slug"]}" class="atlas-course" data-theme="{c["id"]}">
        <div class="atlas-header">{ribbon(c)}<h2>{c["name"]}</h2></div>
        <div class="atlas-layout">
        <aside class="atlas-map"><div class="sticky-side">{atlas_maps(c)}{map_note}
          <div class="topic"><h3>本編　{c["period"]}年</h3><p>{c["question"]}</p></div>
          <a class="head-link" href="{url}">このコースを順に学ぶ {icon("right", 18)}</a>
        </div></aside>
        <div class="atlas-events">
        <section class="atlas-chapter"><h3><a href="{url}#begin"><b>前史</b>{c["pretitle"]}</a></h3><ul>{intro("pre", url + "#begin")}</ul></section>
        {topics}
        <section class="atlas-chapter"><h3><a href="{url}#today"><b>現代への接続</b>{c["nowtitle"]}</a></h3><ul>{intro("now", url + "#today")}</ul></section></div>
        </div></section>'''
    return page(
        "年表と地図",
        f"""<div class="wide directory">{head("年表と地図", "ATLAS", "コースごとに舞台と時代をたどります。年表の出来事を選ぶと、対応する章で続きを読めます。")}
    {choose_course(courses[0]["slug"], "")}{groups}</div>""",
        active="atlas",
        extra=map_dialog(),
    )


def glossary():
    entries = ""
    for name in sorted(terms, key=kana):
        reading, meaning = terms[name]
        links = ""
        for ch in chapters.values():
            if name not in ch["terms"]:
                continue
            c = courses[ch["course"]]
            links += f'<a data-theme="{c["id"]}" href="{ch["href"]}"><i></i>{c["name"]} 第{ch["number"]}章 {icon("chevron", 13)}</a>'
        entries += f"""<article class="definition" id="term-{name}" tabindex="-1">
        <h2>{name}<small>{reading}</small></h2><p>{meaning}</p><div class="usage">{links}</div></article>"""
    return page(
        "用語集",
        f"""<div class="wide directory">{head("用語集", "GLOSSARY", "歴史を読むための言葉を五十音順にまとめました。各用語から、実際に使われている章へ移動できます。")}
    <div class="filter-row"><label class="word-filter js-only">{icon("search", 19)}<input type="search" autocomplete="off" placeholder="用語・読み・説明で絞り込む" aria-label="用語・読み・説明で絞り込む"></label>
    <span role="status" class="word-count">全{len(terms)}語</span></div>
    <div class="dictionary">{entries}</div><p class="no-words" hidden>一致する用語がありません。短い言葉や、ひらがなでもお試しください。</p></div>""",
        active="words",
    )


def about():
    listed = refs(courses)
    sm = [k for k in sources if k.startswith("M")] + ["T42", "C17", "C20"]
    keys = sorted(set(listed) - set(sm))
    return page(
        "この教材について",
        f"""<div class="wide directory about">
    {head("この教材について", "ABOUT", f"「歴史の交差点」は、現代につながる国際関係を漫画で学ぶ、{len(courses)}コース・全{len(chapters)}章の読み物です。")}
    <div class="prose"><h2>知っているニュースから、歴史をさかのぼる</h2>
    <p>大使館が開けば、離れて暮らす家族にすぐ会えるのでしょうか。ある日投票所に並んだ人々は、何を選べたのでしょうか。そんな身近な問いを手がかりに、政策や外交が暮らしを変えていく様子をたどります。</p>
    <ul class="about-links">
      <li><a href="index.html#courses">{icon("grid")}順に学ぶ {icon("right")}</a>各コースの前史から本編へ。最後に、その後の動きを「現代への接続」で読みます。</li>
      <li><a href="comics.html">{icon("book")}漫画から読む {icon("right")}</a>コマ番号の順に読みます。画像を選ぶと1コマずつ拡大でき、文字表示では場面説明とセリフを続けて読めます。</li>
      <li><a href="atlas.html">{icon("map")}年表と地図で見返す {icon("right")}</a>出来事と場所を確認し、もう一度その章へ。用語は各章の解説からも引けます。</li>
    </ul>
    <h2>史実と漫画の読み分け</h2>
    <p>漫画に登場する市民・家族・記者などの人物と会話は教材用の創作です。実在の人物が登場する出来事は、地の文や解説で要約しています。各コマの場面はAIで生成したオリジナルのイメージで、実際の建物、服装、会議の配置や史料の細部とは異なる場合があります。表紙は時代や場所の違う景色を組み合わせています。</p>
    <p>漫画のすぐ下に場面の根拠を記し、解説では文書に書かれた内容と各政府の立場、研究者の分析を区別しています。本文中の角括弧の番号から資料の該当箇所へ進めます。外国語資料は日本語で要約し、日本語の文書を直接引用した箇所は明示しました。</p>
    <h2>対象期間と資料確認日</h2>
    <p>本編の始点は、その地域の歴史の始まりを意味しません。「現代への接続」は、各コースを理解するための事例を選んだものです。最新の戦況、渡航手続き、法令を案内するものではありません。</p>
    <ul class="date-list">{"".join(f'<li><a href="{c["slug"]}/index.html#today">{c["name"]}</a><span>{c["nowspan"]}</span></li>' for c in courses)}</ul>
    <p>資料確認日は{DATE}です。刊行年がない公開解説にはその旨を記載しています。更新される記事は参照した版の年を示しています。</p>
    <h2>閲覧データについて</h2>
    <p>ログイン不要で、確認問題や採点はありません。この教材は検索内容、閲覧履歴、読了状況やしおりを保存せず、外部のアクセス解析も利用していません。通常のブラウザの履歴や配信サービスのアクセスログは各サービスの仕組みに従います。</p></div>
    <section id="references">{label("出典・制作について", "SOURCES")}
    <p>各章にも参照した資料と該当箇所をまとめています。下の一覧では本編と前史・現代への接続の資料をまとめて確認できます。</p>
    {references(keys, "歴史に関する資料", "documents")}
    <h3 id="maps">地図の見方とデータ</h3><p>地図は北を上に描きました。各コースの位置図では、海岸線、川や湖、都市を目印に舞台を示し、国境や支配域は省いています。地名は現在の日本語表記を基本とし、略図の作成に Natural Earth の地形・都市データを使いました。</p>
    <p>「年表と地図」で「世界での位置」を選ぶと、地域図の範囲を世界地図で確かめられます。都市間の距離は、地球を半径6,371 kmの球とみなし、2都市の代表点を地表に沿って最短で結ぶ距離を100 km単位に丸めたものです。実際の移動距離は経路によって変わります。</p>
    <p><a href="russia-ukraine/crimea-and-donbas.html#boundaries">2014年3月末のクリミアを扱う図</a>では、国際的に承認されたウクライナの領域、ロシアの実効支配と境界についての主張を区別しています。Natural Earth の行政区画を ISO 3166-2 のウクライナの区分に基づいてまとめ、当時の決議と法令に照らして線を引きました。海上の境界や戦闘の前線を示す図ではありません。</p>
    {references(sm, "地図の資料", "map-references")}
    <h3>書体</h3><p>このサイトには <a href="assets/fonts/OFL-NotoSansJP.txt">Noto Sans JP</a> と <a href="assets/fonts/OFL-BarlowCondensed.txt">Barlow Condensed</a> のサブセットを収録しています。いずれも SIL Open Font License 1.1 に基づいています。</p>
    </section></div>""",
        active="about",
    )
