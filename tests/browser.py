#!/usr/bin/env python3
"""Optional Playwright test. Mount the output at a project URL and a site root.
The Pages build does not need Playwright or a browser.
"""

import argparse
import shutil
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urlsplit

from playwright.sync_api import expect, sync_playwright

DEFAULT = Path(__file__).resolve().parents[1] / "public"
PREFIX = "/modern-history/"
CHAPTER = "russia-ukraine/revolution.html"
CRIMEA = "russia-ukraine/crimea-and-donbas.html"
parser = argparse.ArgumentParser()
parser.add_argument("--directory", type=Path, default=DEFAULT, help="directory containing index.html")
parser.add_argument("--quick", action="store_true", help="skip the exhaustive layout sweep")
parser.add_argument("--browser", choices=["chromium", "firefox", "webkit"], default="chromium")
parser.add_argument(
    "--local-file", action="store_true", help="also check file: on browsers that permit local files"
)
args = parser.parse_args()
output = args.directory.resolve(strict=True)


@contextmanager
def project_server(prefix=PREFIX):
    class Handler(SimpleHTTPRequestHandler):
        def translate_path(self, path):
            path = unquote(urlsplit(path).path)
            if path.startswith(prefix):
                local = (output / path[len(prefix) :]).resolve()
                if local.is_relative_to(output):
                    return str(local)
            return str(output / "__missing__")

        def log_message(self, *unused):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}{prefix}"
        finally:
            server.shutdown()
            worker.join()


errors = []


def open_page(browser, base, width=1340, js=True, touch=False):
    ctx = browser.new_context(
        locale="ja-JP",
        java_script_enabled=js,
        viewport={"width": width, "height": 850},
        is_mobile=touch and args.browser != "firefox",
        has_touch=touch,
    )
    page = ctx.new_page()
    page.set_default_timeout(5000)
    page.on("pageerror", lambda err: errors.append("JavaScript: " + str(err)))
    page.on(
        "response",
        lambda resp: errors.append(f"{resp.status}: {resp.url}") if resp.status >= 400 else None,
    )
    page.on(
        "requestfailed",
        lambda req: (
            errors.append(f"{req.failure}: {req.url}") if req.failure != "net::ERR_ABORTED" else None
        ),
    )
    page.on(
        "request",
        lambda req: errors.append(f"Outside bundle: {req.url}") if not req.url.startswith(base) else None,
    )
    return page


def close(page):
    state = page.context.storage_state()
    assert not state["cookies"] and not state["origins"], state
    if page.url.startswith("http"):
        assert not page.evaluate("sessionStorage.length")
    page.context.close()


def reader_test(page, base):
    page.goto(base + "index.html")
    page.locator(".hero-action .button").click()
    expect(page).to_have_url(base + CHAPTER)
    expect(page.locator(".chapter-meta")).to_contain_text("ロシアとウクライナ")
    page.locator(".jump-links a[href='#comic']").click()
    expect(page).to_have_url(base + CHAPTER + "#comic")
    page.reload()
    expect(page.locator(".panels .panel-art")).to_have_count(6)
    page.locator(".panel-art").first.click()
    expect(page.locator("#reader")).to_be_visible()
    expect(page.locator(".reader-meta")).to_contain_text("1917年3月")
    expect(page.locator(".frame-back")).to_be_disabled()
    page.keyboard.press("ArrowRight")
    expect(page.locator(".reader-meta")).to_contain_text("2 / 6")
    page.keyboard.press("ArrowLeft")
    expect(page.locator(".reader-meta")).to_contain_text("1 / 6")
    page.keyboard.press("Escape")
    expect(page.locator("#reader")).not_to_be_visible()
    page.locator(".view-mode").click()
    expect(page.locator(".panel-art").first).to_be_hidden()
    expect(page.locator(".alt-text").first).to_be_visible()
    page.locator(".view-mode").click()
    page.locator(".panel-art").last.click()
    page.locator(".frame-next").click()
    expect(page).to_have_url(base + CHAPTER + "#timeline")
    page.locator(".map-open").first.click()
    expect(page.locator("#big-map .map-graphic")).to_be_visible()
    page.keyboard.press("Escape")
    page.locator(".term-item summary").first.click()
    expect(page.locator(".term-item p").first).to_be_visible()
    page.locator(".ref").first.click()
    expect(page.locator(".sources[open] li:target")).to_be_visible()
    page.reload()
    expect(page.locator(".sources[open] li:target")).to_be_visible()
    page.locator(".prevnext .next").click()
    expect(page).to_have_url(base + "russia-ukraine/collectivization.html")
    # Scrolling directly to the previous-chapter link starts lazy thumbnail requests.
    # Decode them before navigating away so WebKit can finish displaying the images.
    related = page.locator("#related")
    related.scroll_into_view_if_needed()
    thumbnails = related.locator("img")
    expect(thumbnails.first).to_be_visible()
    thumbnails.evaluate_all("images => Promise.all(images.map(image => image.decode()))")
    page.locator(".prevnext .prev").click()
    expect(page).to_have_url(base + CHAPTER)
    page.locator(".prevnext .prev").click()
    expect(page).to_have_url(base + "russia-ukraine/index.html#begin")
    page.locator(".toc-link").last.click()
    page.locator(".prevnext .next").click()
    expect(page).to_have_url(base + "russia-ukraine/index.html#today")
    page.goto(base + CRIMEA + "#boundaries")
    page.locator(".legend input[value=claim]").uncheck()
    expect(page.locator(".case-map .layer-claim")).to_be_hidden()
    page.locator(".case-map .map-open").click()
    expect(page.locator("#big-map .layer-claim")).to_be_hidden()
    expect(page.locator("#big-map .layer-control")).to_be_visible()
    page.keyboard.press("Escape")


def directory_test(page, base):
    page.goto(base + "comics.html")
    expect(page.locator(".comic-link:visible")).to_have_count(26)
    page.locator('[data-tab="china-taiwan"]').click()
    expect(page.locator(".comic-link:visible")).to_have_count(6)
    page.reload()
    expect(page.locator("[data-group]:visible h2")).to_have_text("中国と台湾")
    page.locator('[data-tab="all"]').click()
    expect(page.locator(".comic-link:visible")).to_have_count(26)
    page.go_back()
    expect(page.locator(".comic-link:visible")).to_have_count(6)
    page.locator(".comic-link:visible").first.click()
    expect(page).to_have_url(base + "china-taiwan/change-of-rule.html#comic")
    page.goto(base + "atlas.html#us-iran")
    expect(page.locator("[data-group]:visible h2")).to_have_text("アメリカとイラン")
    page.locator('[aria-controls="world-i"]').click()
    expect(page.locator("#world-i")).to_contain_text("10,200 km")
    expect(page.locator("#local-i")).to_be_hidden()
    page.locator("#world-i .map-open").click()
    expect(page.locator("#big-map .world-map")).to_be_visible()
    page.keyboard.press("Escape")
    page.locator('[aria-controls="local-i"]').click()
    expect(page.locator("#local-i")).to_be_visible()
    page.locator('[data-tab="us-cuba"]').click()
    expect(page.locator("[data-group]:visible h2")).to_have_text("アメリカとキューバ")
    page.locator(".atlas-course:visible li:not(.outside) a").first.click()
    expect(page).to_have_url(base + "us-cuba/revolution.html#timeline")
    page.keyboard.press("/")
    expect(page.locator("#searchBox")).to_be_focused()
    page.locator("#searchBox").fill("１９６２年　キューバ危機")
    expect(page.locator(".hit").first).to_contain_text("1962年のキューバ危機")
    page.locator("#searchBox").press("Enter")
    expect(page).to_have_url(base + "us-cuba/missile-crisis.html")
    page.locator(".search-open").click()
    page.locator("#searchBox").fill("外交承認")
    page.locator(".hit").first.click()
    expect(page.locator(".definition:target h2")).to_contain_text("外交承認")
    page.locator(".word-filter input").fill("かいけつしないけんさくご")
    expect(page.locator(".no-words")).to_be_visible()
    page.locator(".word-filter input").fill("ガイコウショウニン")
    expect(page.locator(".definition:visible")).to_have_count(1)
    page.locator(".word-filter input").fill("")
    expect(page.locator(".definition:visible")).to_have_count(52)


def mobile_test(page, base):
    page.goto(base + "index.html")
    page.locator(".hamburger summary").tap()
    page.locator(".hamburger nav a[href='comics.html']").tap()
    page.locator(".comic-link").first.tap()
    page.locator(".panel-art").first.tap()
    # Synthetic touch events exercise the viewer's horizontal swipe handler.
    page.locator("#reader").evaluate("""el=>{
      // WebKit doesn't expose a public Touch constructor.
      const point=x=>({identifier:1,target:el,clientX:x,clientY:180});
      for (const [type,x] of [["touchstart",290],["touchend",70]]) {
        const event=new Event(type,{bubbles:true});
        Object.defineProperties(event,{
          touches:{value:type==="touchstart"?[point(x)]:[]},
          changedTouches:{value:[point(x)]}
        });
        el.dispatchEvent(event);
      }
    }""")
    expect(page.locator(".reader-meta")).to_contain_text("2 / 6")
    page.locator("#reader .close").tap()
    page.locator(".jump-links a[href='#story']").tap()
    expect(page).to_have_url(base + CHAPTER + "#story")
    page.locator(".map-open").first.tap()
    expect(page.locator(".map-scroll")).to_be_visible()
    assert page.locator(".map-scroll").evaluate("s=>s.scrollWidth>s.clientWidth")
    page.keyboard.press("Escape")


def layout_test(page, base):
    issues = []
    widths = [320, 375, 390, 500, 600, 650, 651, 760, 768, 975, 976, 1024, 1140, 1280, 1440, 1920]
    paths = sorted(p.relative_to(output).as_posix() for p in output.rglob("*.html"))
    for path in paths:
        page.goto(base + path)
        page.evaluate("document.fonts.ready")
        page.evaluate("""Promise.all(Array.from(document.images).map(i=>{
            i.loading='eager';return i.decode();
        }))""")
        for width in widths:
            page.set_viewport_size({"width": width, "height": 850})
            result = page.evaluate("""() => {
              const bad=[];
              if (document.documentElement.scrollWidth>window.innerWidth+1) bad.push('page overflow');
              const nodes=document.querySelectorAll('body:not(.home) main .panel, .toolset, .brand, .desktop-links, .table-box, .course-card, .card-bottom, .chapter-meta, .jump-links, .catalog-head,.point,.comic-tools,.course-switch, .hero-action, .parallel th,.parallel td, .map-line, .hero h1 .title-1, .hero-inner p, .legend,.ref-title,.atlas-header');
              for (const node of nodes) {
                 const rect=node.getBoundingClientRect();
                 if (!rect.width) continue;
                 if (rect.left< -1||rect.right>window.innerWidth+1||
                    (node.clientWidth && node.scrollWidth>node.clientWidth+2)) bad.push(node.className||node.tagName);
              }
              return bad;
            }""")
            if result:
                issues.append([path, width, result])
    assert not issues, issues[:30]
    print(f"Verified {len(widths) * len(paths)} layouts, from {widths[0]} to {widths[-1]}px", flush=True)


with project_server() as http, project_server("/") as root, sync_playwright() as pw:
    engine = getattr(pw, args.browser)
    exe = shutil.which("chromium") if args.browser == "chromium" else None
    browser = engine.launch(headless=True, executable_path=exe)
    print("Browser:", args.browser, browser.version, flush=True)
    for base in [http, root] + ([output.as_uri() + "/"] if args.local_file else []):
        page = open_page(browser, base)
        reader_test(page, base)
        directory_test(page, base)
        close(page)
        print(f"Reader, navigation, filters and search: {base}", flush=True)
    phone = open_page(browser, http, 390, touch=True)
    mobile_test(phone, http)
    close(phone)
    plain = open_page(browser, http, 390, js=False, touch=True)
    plain.goto(http + "comics.html")
    expect(plain.locator(".comic-link:visible")).to_have_count(26)
    plain.locator(".comic-link").first.click()
    expect(plain.locator(".voice:visible")).to_have_count(6)
    expect(plain.locator(".view-mode")).to_be_hidden()
    plain.locator(".sources summary").click()
    expect(plain.locator(".sources li").first).to_be_visible()
    plain.goto(http + "atlas.html")
    expect(plain.locator(".map-graphic:visible")).to_have_count(8)
    close(plain)
    print("Mobile navigation, gestures and JavaScript-disabled reading passed", flush=True)
    if not args.quick:
        page = open_page(browser, http)
        layout_test(page, http)
        close(page)
    browser.close()
assert not errors, errors[:12]
print("No failed loads, external requests, JavaScript errors or saved browser state.")
