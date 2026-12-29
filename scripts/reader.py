"""One stable HTML document per chapter. The complete story works without JS."""

from html import escape as esc

from design import crumb, icon, label, page
from library import (
    cite,
    courses,
    map_dialog,
    map_figure,
    panel_image,
    parallel,
    references,
    related_pages,
    terms_box,
    years,
)


def pane(ch, n, items):
    when, name, words, desc = map(esc, items)
    nar = name == "地の文"
    return f'''<figure class="panel {"narration" if nar else "dialogue"}">
    <a class="panel-art" href="{panel_image(ch, n, "../")}" aria-haspopup="dialog">
     <span class="point"><b>{n}<span class="visually-hidden">コマ目</span></b><span>{when}</span></span>
     <img src="{panel_image(ch, n, "../")}" alt="{desc}" width="619" height="410" loading="{"lazy" if n > 2 else "eager"}">
     <span class="enlarge js-only">{icon("zoom", 18)}<span class="visually-hidden">このコマを拡大</span></span></a>
    <figcaption><div class="alt-text"><b>{n}　{when}</b>　{desc}</div>
    <div class="voice">{"" if nar else f'<span class="speaker">{name}</span>'}<p>{words}</p></div></figcaption></figure>'''


def comic(ch):
    tiles = "".join(pane(ch, n, p) for n, p in enumerate(ch["panels"], 1))
    return f"""<section id="comic" class="comic-block">
     <div class="comic-tools">
        <h2><span>{icon("comic", 21)}漫画</span>{ch["comic_title"]}</h2>
        <button class="view-mode js-only" aria-pressed="false" aria-controls="panels">{icon("text", 18)}<span>文字で読む</span></button>
     </div>
     <p class="scene">{icon("pin", 18)}{ch["setting"]}</p>
     <p class="fiction">人物と会話は教材用の創作です。<span>コマ番号の順にお読みください。</span></p>
     <div class="panels" id="panels">{tiles}</div>
     <p class="basis"><b>場面の根拠</b>　{cite(ch["basis"])}</p>
     </section>"""


def viewer(ch):
    return f'''<dialog class="panel-viewer" aria-label="漫画の拡大表示" id="reader">
    <div class="dialog-head"><div class="reader-meta" aria-live="polite"></div><button class="close" data-close aria-label="漫画の拡大を閉じる">{icon("close", 25)}</button></div>
    <div class="reader-frame"><img alt="" width="619" height="410" src="{panel_image(ch, 1, "../")}"></div>
    <div class="reader-caption" aria-live="polite"></div>
    <div class="dialog-controls"><button class="frame-back">{icon("left", 19)}前のコマ</button><div class="reader-dots" aria-hidden="true"></div><button class="frame-next"><span>次のコマ</span>{icon("right", 19)}</button></div>
    </dialog>'''


def prevnext(c, ch):
    idx = ch["number"] - 1
    items = c["chapters"]
    before = "index.html#begin" if not idx else items[idx - 1]["slug"] + ".html"
    after = "index.html#today" if idx == len(items) - 1 else items[idx + 1]["slug"] + ".html"
    btext = c["pretitle"] if not idx else items[idx - 1]["title"]
    atext = c["nowtitle"] if idx == len(items) - 1 else items[idx + 1]["title"]
    return f'''<nav aria-label="前後の章" class="prevnext">
      <a class="prev" href="{before}">{icon("left", 22)}<div><small>{"前史へ" if not idx else "前の章へ"}</small><strong>{btext}</strong></div></a>
      <a class="next" href="{after}"><div><small>{"現代への接続" if idx == len(items) - 1 else "次の章へ"}</small><strong>{atext}</strong></div>{icon("right", 22)}</a></nav>'''


def relations(ch):
    rows = ""
    for actor, direction, other, action, when, source in ch["relations"]:
        both = direction == "↔"
        meaning = "と" if both else "から"
        end = "の間" if both else "へ"
        text = f"{when}。{actor}{meaning}{other}{end}。{action}。"
        rows += f'''<li>
        <div class="flow" role="img" aria-label="{esc(text)}">
         <strong>{esc(actor)}</strong>
         <span class="exchange"><small>{esc(when)}</small><b>{esc(action)}</b><i class="{"both" if both else "toward"}"></i></span>
         <strong>{esc(other)}</strong>
        </div>{cite("[" + source + "]")}</li>'''
    return f"""<section class="lesson-block connections" id="relations">
     {label("当事者の関係", "RELATIONS")}<ul>{rows}</ul></section>"""


def border_lesson(ch):
    if ch["id"] in ("u3", "u4", "u5", "u8"):
        return f'<a class="subtle-link case-link" href="crimea-and-donbas.html#boundaries">{icon("map", 18)}2014年のクリミアの地図を読む {icon("right", 15)}</a>'
    if ch["id"] != "u7":
        return ""
    return f"""<section class="lesson-block" id="boundaries">
    {label("地図で読むクリミア", "MAP")}
    <figure class="map-box case-map">
    <div class="map-line">{icon("map", 19)}<strong>2014年3月末のクリミア半島</strong>
    <button class="map-open js-only" aria-label="クリミアの地図を拡大する" aria-haspopup="dialog">{icon("zoom", 18)}拡大</button></div>
    <div class="map-graphic" role="img" aria-label="ウクライナ南部のクリミア半島。2014年3月末にはロシアの支配下に入り、ロシアは半島北部を国境と主張したが、国際的に承認されたウクライナの領域には半島が含まれる。">
    <img src="../assets/maps/crimea-base.svg" width="860" height="515" alt="">
    <img class="layer-control" src="../assets/maps/crimea-control.svg" width="860" height="515" alt="">
    <img class="layer-claim" src="../assets/maps/crimea-claim.svg" width="860" height="515" alt="">
    <svg viewBox="0 0 860 515" class="places" aria-hidden="true">
     <text x="137" y="100" text-anchor="middle" class="inset-label">ウクライナ</text>
     <text x="520" y="76" text-anchor="middle">ウクライナ南部</text>
     <text x="682" y="175" class="sea">アゾフ海</text>
     <text x="177" y="360" class="sea">黒 海</text>
     <text x="438" y="302" text-anchor="middle">クリミア半島</text>
     <g class="city"><circle cx="434.3" cy="342" r="6"/><text x="451" y="350">シンフェロポリ</text></g>
     <g class="city"><line x1="378.4" y1="386" x2="330" y2="420"/><circle cx="378.4" cy="386" r="6"/><text x="320" y="429" text-anchor="end">セヴァストポリ</text></g>
     <g class="north" transform="translate(821 49)"><path d="M0 4 10 28 0 22 -10 28Z" fill="currentColor"/><text text-anchor="middle" y="0">N</text></g>
    </svg></div>
    <fieldset class="legend"><legend>凡例と表示の切り替え</legend>
     <div><i class="recognized"></i>青い輪郭　国際的に承認されたウクライナの領域（左上）</div>
     <label><input type="checkbox" checked value="control"><i class="controlled"></i><span>斜線　ロシアが実効支配した半島</span></label>
     <label><input type="checkbox" checked value="claim"><i class="claimed"></i><span>破線　ロシアが「国境」と主張した陸上の境界</span></label>
    </fieldset>
    <figcaption>2014年3月末の概略。斜線はクリミア自治共和国とセヴァストポリ市の行政域をもとに作図。海上の境界や部隊の位置は省いています。<a href="../about.html#maps">地図の出典</a></figcaption>
    </figure>
    <div class="map-lesson"><h3>同じ場所に、なぜ違う線が引かれる？</h3>
    <p>{cite("ロシアは半島を掌握し、3月21日の国内法で半島北部の陸上の境界を自国の国境としました。[U32][U73] 3月27日、国連総会はウクライナの国際的に承認された国境内での領土保全を確認しました。左上の青い輪郭が半島を含んでいるのはそのためです。[U12]")}</p></div>
    </section>"""


def read(ch):
    c = courses[ch["course"]]
    paragraphs = "".join(
        f'<section class="prose"><h3>{t}</h3><p>{cite(p)}</p></section>' for t, p in ch["story"]
    )
    nav = "".join(
        f'<a href="#{k}">{t}</a>'
        for k, t in [
            ("comic", "漫画"),
            ("timeline", "年表"),
            ("relations", "関係図"),
            ("story", "解説"),
            ("terms", "用語"),
            ("summary", "要点"),
            ("references", "出典"),
            ("related", "関連章"),
        ]
    )
    intro = f"""<header class="chapter-head">
    <div class="chapter-meta"><a href="index.html">{c["name"]}</a><span>第{ch["number"]}章</span><span>{years(ch["span"])}</span></div>
    <h1>{ch["title"]}</h1><p class="question">{ch["question"]}</p><div class="polity">{ch["politics"]}</div>
    </header>"""
    story = f"""<section class="lesson-block" id="timeline">{label("並行年表", "TIMELINE")}
    {parallel(ch)}<a class="subtle-link" href="../atlas.html#{c["slug"]}">コース全体の年表と地図 {icon("right", 17)}</a></section>
    {relations(ch)}
    <section class="lesson-block story" id="story">{label("背景を読み解く", "STORY")}{paragraphs}</section>
    {border_lesson(ch)}
    <section class="lesson-block" id="terms">{label("この章の用語", "GLOSSARY")}{terms_box(ch)}</section>
    <section class="summary" id="summary"><h2>{icon("flag", 22)}この章の要点</h2><p>{ch["takeaway"]}</p></section>
    {references(ch["sources"])}
    {prevnext(c, ch)}
    <section id="related" class="related">{label("関連する章", "RELATED")}<div class="related-links">{related_pages(ch)}</div></section>
    <a href="index.html#toc" class="quiet-link">{icon("list")}コースの目次に戻る</a>"""
    fast = f'<nav class="jump-links" aria-label="この章の目次">{nav}</nav>'
    body = f"""<div class="wide chapter">
    {crumb([(c["name"], "index.html"), ("第" + str(ch["number"]) + "章", "")], "../")}
    <article class="body-grid chapter-layout">
    {intro}
    <div class="reading">{comic(ch)}{story}</div>
    <aside class="side"><div class="sticky-side">
    {map_figure(c, "../", ch)}
    <div class="jump-box"><h2>{icon("list", 18)}この章の目次</h2>{fast}</div>
    <a class="back-toc" href="index.html#toc">{icon("shelf", 18)}コースの目次へ {icon("right", 17)}</a>
    </div></aside>
    </article></div>"""
    return page(
        ch["title"] + " ｜ " + c["name"] + " 第" + str(ch["number"]) + "章",
        body,
        "../",
        "comics",
        c["id"],
        ch["question"],
        extra=viewer(ch) + map_dialog(),
    )
