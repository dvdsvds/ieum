#!/usr/bin/env python3
import html, json, re, shutil
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
OUT = HERE / "_site"
SITE = "https://dvdsvds.github.io/ieum/"
REPO = "https://github.com/dvdsvds/ieum"
VERSION = re.search(r"project\(ieum VERSION ([\d.]+)", (ROOT / "CMakeLists.txt").read_text())[1]
EXAMPLES = ROOT / "libs/itda/examples"
SNIPPETS = {p.stem: p for p in (HERE / "snippets").glob("*.cpp")}
SNIPPETS |= {key: EXAMPLES / f"{name}.cpp" for key, name in dict(router="http_router", json="http_json", chat="websocket_chat", tcp="tcp_line_server", https="https_server",
                                                              client="http_client", files="http_files", offload="offload").items()}

LANG = "ko"
UI = dict(home="홈", docs="문서", api="API 레퍼런스", project="프로젝트", search="검색", search_label="문서 검색", no_hits="결과가 없습니다. 다른 단어로 찾아 보세요.",
          copy="복사", copied="복사됨", menu="메뉴", close="닫기", skip="본문으로 건너뛰기", toc="목차", filter="제목으로 찾기", on_page="이 문서의 내용",
          prev="이전", next="다음", edit="GitHub에서 편집", article="문서", overview="개요", theme="테마", dark="어둡게", light="밝게",
          lost="페이지를 찾을 수 없음", lost_text="요청한 페이지가 없습니다.", back="문서 홈으로 가기")

TREE = [("docs", UI["docs"], ["docs/getting-started", "docs/installation", "docs/quick-start", "docs/core-concepts", "docs/architecture", "docs/tutorials", "docs/examples", "docs/troubleshooting"]),
        ("api", UI["api"], ["api/index", ("itda", ["api/http", "api/client", "api/websocket", "api/runtime", "api/json", "api/tls"]), ("dure", ["api/dure"])]),
        ("project", UI["project"], ["project/index", "project/design-principles", "project/quality", "project/roadmap", "project/changelog", "project/contributing", "project/license"])]
TOP = [("docs", UI["docs"], "docs/getting-started"), ("api", UI["api"], "api/index"), ("project", UI["project"], "project/index")]
flat = lambda items: [p for i in items for p in (flat(i[1]) if isinstance(i, tuple) else [i])]
PAGES = [p for _, _, items in TREE for p in flat(items)]

url = lambda page: page.removesuffix("index") if page.endswith("index") else page + "/"
slug = lambda text: re.sub(r"[^a-z0-9가-힣]+", "-", text.lower()).strip("-")
source = lambda page: (HERE / "content" / f"{page}.md").read_text()
title = lambda page: source(page).split("\n", 1)[0].removeprefix("# ")
label = lambda page: UI["overview"] if page.endswith("index") else title(page)
section_of = lambda page: next(s for s, _, items in TREE if page in flat(items))

CPP = re.compile(r'(?P<c>//.*)|(?P<s>"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])\'|(?<=#include )<[^>\n]+>)|(?P<p>#include|#pragma)'
                 r'|(?P<k>\b(?:auto|bool|break|case|catch|char|class|co_await|co_return|co_yield|const|constexpr|default|else|enum|for|if|inline|int|mutable|namespace|noexcept|nullptr|return|static|struct|template|throw|true|false|try|typename|using|void|while)\b)'
                 r'|(?P<t>\b(?:std|Async|Task|Response|Request|Router|Json|State|Body|WebSocket|Group|EventLoop|TcpStream|TcpListener|TlsContext|TlsStream|Pool|Options|ClientOptions|Error|BadRequest)\b)'
                 r'|(?P<f>\b[a-z_]\w*(?=\())|(?P<n>\b\d[\d\'_.]*\b)')
SHELL = re.compile(r"(?P<c>(?<!\S)#.*)|(?P<s>\"[^\"\n]*\"|'[^'\n]*')|(?P<k>(?m:^)(?:cmake|curl|ctest|openssl|git|python3)\b)|(?P<o>(?<=\s)--?[\w-]+)")
CMAKE = re.compile(r"(?P<c>#.*)|(?P<s>\"[^\"\n]*\")|(?P<k>\b(?:cmake_minimum_required|project|include|add_executable|add_subdirectory|target_link_libraries|find_package|set|FetchContent_Declare|FetchContent_MakeAvailable)\b)|(?P<t>ieum::\w+)|(?P<o>\b[A-Z][A-Z_]{2,}\b)")
CONSOLE = re.compile(r"(?P<p>(?m:^)\$ )|(?P<c>(?m:^)(?!\$ ).+)")
LANGS = {"cpp": ("C++", CPP), "sh": ("Shell", SHELL), "cmake": ("CMake", CMAKE), "console": ("터미널", CONSOLE), "text": ("텍스트", None)}


def highlight(code, lang):
    pattern = LANGS[lang][1]
    if not pattern: return html.escape(code)
    out, last = [], 0
    for m in pattern.finditer(code):
        out += [html.escape(code[last:m.start()]), f'<span class="{m.lastgroup}">{html.escape(m[0])}</span>']
        last = m.end()
    return "".join(out) + html.escape(code[last:])


def expand(code):
    return re.sub(r"\{\{include (\w+)\}\}", lambda m: SNIPPETS[m[1]].read_text().rstrip(), code)


def block(code, lang, name=None):
    head = f'<span class="lang">{LANGS[lang][0]}</span>' + (f'<span class="file">{html.escape(name)}</span>' if name else "")
    return f'<figure class="code"><figcaption>{head}<button type="button" class="copy">{UI["copy"]}</button></figcaption><pre tabindex="0"><code>{highlight(expand(code), lang)}</code></pre></figure>'


def tabs(name, items):
    key = slug(name)
    bar = "".join(f'<button type="button" role="tab" id="{key}-t{i}" aria-controls="{key}-p{i}" aria-selected="{str(i == 0).lower()}"{"" if i == 0 else " tabindex=\"-1\""}>{html.escape(text)}</button>' for i, (text, _, _) in enumerate(items))
    panels = "".join(f'<div role="tabpanel" id="{key}-p{i}" aria-labelledby="{key}-t{i}"{"" if i == 0 else " hidden"}><pre tabindex="0"><code>{highlight(expand(code), lang)}</code></pre></div>' for i, (_, code, lang) in enumerate(items))
    return f'<div class="code tabs"><div class="tabbar"><div role="tablist" aria-label="{html.escape(name)}">{bar}</div><button type="button" class="copy">{UI["copy"]}</button></div>{panels}</div>'


def inline(text, root):
    parts = re.split(r"(`[^`]*`)", text)
    for i, part in enumerate(parts):
        parts[i] = f"<code>{html.escape(part[1:-1])}</code>" if i % 2 else re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(part, quote=False))
    def link(m):
        external = not m[2].startswith("@")
        return f'<a href="{m[2] if external else root + url(m[2][1:])}"{" class=\"ext\"" if external else ""}>{m[1]}</a>'
    return re.sub(r"\[((?:[^\]\[]|\[[^\]]*\])+?)\]\((@[\w/-]+|https?://[^)]+)\)", link, "".join(parts))


def markdown(text, root):
    out, toc, lines, i, seen = [], [], text.split("\n"), 0, set()
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            end = next(j for j in range(i + 1, len(lines)) if lines[j] == "```")
            out.append(block("\n".join(lines[i + 1:end]), line[3:] or "text")); i = end + 1; continue
        if m := re.match(r"(#{1,3}) (.*)", line):
            level, name = len(m[1]), m[2]
            if level > 1:
                anchor = slug(name)
                while anchor in seen: anchor += "-2"
                seen.add(anchor); toc.append((anchor, name, level))
                out.append(f'<h{level} id="{anchor}">{inline(name, root)}<a class="anchor" href="#{anchor}" aria-label="이 섹션 링크">#</a></h{level}>')
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([inline(c.strip(), root) for c in lines[i].strip("|").split("|")]); i += 1
            head = "".join(f'<th scope="col">{c}</th>' for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows[2:])
            out.append(f'<div class="table"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'); continue
        elif m := re.match(r"(-|\d+\.) ", line):
            tag, items = ("ul" if m[1] == "-" else "ol"), []
            while i < len(lines) and (n := re.match(r"(-|\d+\.) (.*)", lines[i])):
                items.append(f"<li>{inline(n[2], root)}</li>"); i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>"); continue
        elif line.strip(): out.append(f"<p>{inline(line, root)}</p>")
        i += 1
    return "\n".join(out), toc


THEME = "<script>try{document.documentElement.dataset.theme=localStorage.getItem('ieum-theme')||'dark'}catch{}</script>"


def shell(path, name, description, section, body, root):
    home = root or "./"
    nav = "".join(f'<a href="{root}{url(t)}"{" aria-current=\"true\"" if s == section else ""}>{text}</a>' for s, text, t in TOP)
    return f"""<!DOCTYPE html>
<html lang="{LANG}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="IEUM">
<meta property="og:title" content="{html.escape(name)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{SITE}{path}">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
{THEME}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="{root}style.css">
</head>
<body data-root="{root}">
<a class="skip" href="#main">{UI["skip"]}</a>
<header class="top"><div class="bar">
<a class="brand" href="{home}">IEUM</a>
<nav id="nav" class="primary" aria-label="주 메뉴">{nav}<a class="ext" href="{REPO}">GitHub</a></nav>
<button type="button" class="find" aria-haspopup="dialog" aria-label="{UI["search"]}"><kbd>/</kbd></button>
<button type="button" class="menu" aria-expanded="false" aria-controls="nav">{UI["menu"]}</button>
</div></header>
{body}
<footer class="foot"><div class="wrap">
<div class="foot-links"><a href="{root}docs/getting-started/">{UI["docs"]}</a><a href="{root}api/">{UI["api"]}</a><a href="{root}project/changelog/">변경 기록</a><a href="{root}project/license/">라이선스</a><a class="ext" href="{REPO}">GitHub</a></div>
<div class="foot-meta"><label class="theme">{UI["theme"]}<select id="theme"><option value="dark">{UI["dark"]}</option><option value="light">{UI["light"]}</option></select></label><span>IEUM v{VERSION} · MIT 라이선스 · © 2026 ieum-net 기여자</span></div>
</div></footer>
<dialog id="search" aria-label="{UI["search_label"]}"><div class="search-bar"><input id="q" type="search" aria-label="{UI["search"]}" autocomplete="off" spellcheck="false"><button type="button" class="close">{UI["close"]}</button></div><ul id="hits"></ul><p id="none" hidden>{UI["no_hits"]}</p></dialog>
<script src="{root}search-index.js" defer></script>
<script src="{root}app.js" defer></script>
</body>
</html>
"""


def write(path, text):
    (OUT / path).parent.mkdir(parents=True, exist_ok=True)
    (OUT / path).write_text(text)


def summary(page):
    text = re.sub(r"(?s)```.*?```", "", source(page))
    line = next((l for l in text.split("\n")[1:] if l.strip() and l[0] not in "#|`-1234567890"), title(page))
    return re.sub(r"[`*]|\[|\]\([^)]*\)", "", line)[:155]


def tree(items, page, root):
    out = []
    for item in items:
        if isinstance(item, tuple):
            name, children = item
            out.append(f'<li><details{" open" if page in flat(children) else ""}><summary>{name}</summary><ul>{tree(children, page, root)}</ul></details></li>')
        else:
            out.append(f'<li><a href="{root}{url(item)}"{" aria-current=\"page\"" if item == page else ""}>{label(item)}</a></li>')
    return "".join(out)


def doc_page(page):
    section = section_of(page)
    root = "../" * url(page).count("/")
    content, toc = markdown(source(page), root)
    nodes = "".join(f'<li><details{" open" if s == section else ""}><summary>{name}</summary><ul>{tree(items, page, root)}</ul></details></li>' for s, name, items in TREE)
    n = PAGES.index(page)
    turn = "".join(f'<a class="{cls}" href="{root}{url(PAGES[j])}"><small>{text}</small><span>{title(PAGES[j])}</span></a>' for j, cls, text in [(n - 1, "prev", UI["prev"]), (n + 1, "next", UI["next"])] if 0 <= j < len(PAGES))
    group = next(name for s, name, _ in TREE if s == section)
    crumbs = f'<nav class="crumbs" aria-label="현재 위치"><ol><li><a href="{root}">IEUM</a></li><li><a href="{root}{url(next(t for s, _, t in TOP if s == section))}">{group}</a></li><li><span aria-current="page">{label(page)}</span></li></ol></nav>'
    links = "".join(f'<li class="l{level}"><a href="#{a}">{inline(t, root)}</a></li>' for a, t, level in toc)
    rail = f'<aside class="rail" aria-label="{UI["on_page"]}"><h2>{UI["on_page"]}</h2><ul>{links}</ul></aside>' if toc else '<aside class="rail"></aside>'
    inner = f'<details class="inline-toc"><summary>{UI["on_page"]}</summary><ul>{links}</ul></details>' if toc else ""
    body = f"""<div class="subbar"><div class="subbar-in"><button type="button" class="toc-toggle" aria-expanded="false" aria-controls="side">{UI["toc"]}</button>{crumbs}</div></div>
<div class="layout">
<aside class="side" id="side" aria-label="{UI["toc"]}"><input type="search" class="filter" placeholder="{UI["filter"]}" aria-label="{UI["filter"]}" autocomplete="off"><nav><ul class="tree">{nodes}</ul></nav><p class="tree-none" hidden>{UI["no_hits"]}</p></aside>
<main id="main" class="content">
<article class="prose"><h1>{inline(title(page), root)}</h1>
<p class="meta"><span>{UI["article"]}</span><span>v{VERSION}</span><a class="ext" href="{REPO}/blob/web/website/content/{page}.md">{UI["edit"]}</a></p>
{inner}{content}</article>
<nav class="turn" aria-label="이전과 다음 문서">{turn}</nav></main>
{rail}
</div>"""
    write(url(page) + "index.html", shell(url(page), f"{title(page)} · IEUM", summary(page), section, body, root))


def card(name, groups):
    inner = "".join(f'<h3>{kind}</h3><ul>' + "".join(f'<li><a href="{href}"{" class=\"ext\"" if href.startswith("http") else ""}>{text}</a></li>' for text, href in links) + "</ul>" for kind, links in groups)
    return f'<li class="card"><h2>{name}</h2>{inner}</li>'


def home():
    install = re.search(r"```cmake\n(.*?)```", source("docs/installation"), re.S)[1].rstrip()
    terminal = "$ cmake -S . -B build && cmake --build build && ./build/app\n$ curl localhost:8080/\nhello\n$ curl localhost:8080/users/7\n{\"id\":7}\n$ curl -i localhost:8080/users/abc\nHTTP/1.1 400 Bad Request"
    hero = tabs("빠른 예제", [("main.cpp", "{{include hello}}", "cpp"), ("CMakeLists.txt", install, "cmake"), ("터미널", terminal, "console")])
    p = lambda page: (title(page), url(page))
    cards = "".join([
        card("IEUM 시작하기", [("시작", [p("docs/getting-started"), p("docs/installation")]), ("빠른 시작", [p("docs/quick-start")]), ("튜토리얼", [p("docs/tutorials"), p("docs/examples")])]),
        card("개념", [("개념", [p("docs/core-concepts"), p("docs/architecture"), p("project/design-principles")]), ("문제 해결", [p("docs/troubleshooting")])]),
        card("itda 네트워크", [("레퍼런스", [p("api/http"), p("api/client"), p("api/websocket"), p("api/runtime"), p("api/json"), p("api/tls")])]),
        card("dure 스레드 풀", [("레퍼런스", [p("api/dure")]), ("튜토리얼", [("블로킹 없이 느린 작업 처리", "docs/tutorials/#" + slug("블로킹 없이 느린 작업 처리"))])]),
        card("새 소식", [("릴리스 노트", [p("project/changelog")]), ("계획", [p("project/roadmap")]), ("품질", [p("project/quality")])]),
        card("프로젝트", [("기여", [p("project/contributing"), ("GitHub 저장소", REPO), ("이슈", f"{REPO}/issues")]), ("법적 고지", [p("project/license")])])])
    body = f"""<main id="main" class="home">
<section class="banner"><div class="wrap banner-grid">
<div class="banner-text">
<p class="eyebrow">C++20 · Linux · MIT · v{VERSION}</p>
<h1>IEUM 문서</h1>
<p class="lead">Linux용 C++20 코루틴 네트워크 라이브러리 itda와 스레드 풀 dure의 설치, 개념, API를 다룹니다.</p>
<p class="actions"><a class="button primary" href="docs/getting-started/">시작하기</a><a class="button ext" href="{REPO}">GitHub에서 보기</a></p>
</div>
{hero}
</div></section>
<section class="wrap block" aria-labelledby="browse"><h2 id="browse">문서 둘러보기</h2><ul class="cards">{cards}</ul></section>
</main>"""
    write("index.html", shell("", "IEUM 문서 · C++20 코루틴 HTTP 서버와 네트워크 라이브러리", "IEUM은 서드파티 의존성 없는 Linux용 C++20 코루틴 HTTP 서버이자 네트워크 라이브러리입니다. OpenSSL은 TLS에만 씁니다.", None, body, ""))


def search_index():
    entries = []
    for page in PAGES:
        group = next(name for s, name, items in TREE if page in flat(items))
        parts = re.split(r"(?m)^## (.*)$", source(page))
        for heading, text in [("", parts[0].split("\n", 1)[1])] + list(zip(parts[1::2], parts[2::2])):
            plain = re.sub(r"```\w*|\{\{include \w+\}\}|\]\([^)]*\)|[`|*\[#]|---", " ", text)
            entries.append(dict(t=title(page), g=group, h=heading.replace("`", ""), u=url(page) + (f"#{slug(heading)}" if heading else ""), s=" ".join(plain.split())))
    write("search-index.js", "window.SEARCH_INDEX = " + json.dumps(entries, ensure_ascii=False) + ";\n")


shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
home()
for page in PAGES: doc_page(page)
search_index()
for name in ("style.css", "app.js", "favicon.svg"): shutil.copy(HERE / name, OUT / name)
base = "/" + SITE.split("/", 3)[3]
write("404.html", shell("404.html", f'{UI["lost"]} · IEUM', UI["lost"], None, f'<main id="main" class="wrap lost"><p class="eyebrow">404</p><h1>{UI["lost"]}</h1><p>{UI["lost_text"]}</p><p><a class="button" href="{base}">{UI["back"]}</a></p></main>', base))
urls = [""] + [url(p) for p in PAGES]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
write(".nojekyll", "")
print(len(urls), "pages")
