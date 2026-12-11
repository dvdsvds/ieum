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

AREAS = [
    ("docs", "문서", ["docs/index", "docs/installation", "docs/quick-start", "docs/structure"]),
    ("libs", "라이브러리", ["libs/index",
                          ("itda", ["libs/itda/index",
                                    ("가이드", ["libs/itda/concepts", "libs/itda/architecture", "libs/itda/tutorials", "libs/itda/examples", "libs/itda/troubleshooting"]),
                                    ("API 레퍼런스", ["libs/itda/http", "libs/itda/client", "libs/itda/websocket", "libs/itda/runtime", "libs/itda/json", "libs/itda/tls"])]),
                          ("dure", ["libs/dure/index",
                                    ("API 레퍼런스", ["libs/dure/pool"])])]),
    ("project", "프로젝트", ["project/index", "project/design-principles", "project/quality", "project/roadmap", "project/changelog", "project/contributing", "project/license"]),
]
LABELS = {"libs/index": "라이브러리 목록", "project/index": "개요"}

flat = lambda items: [p for i in items for p in (flat(i[1]) if isinstance(i, tuple) else [i])]
PAGES = [p for _, _, items in AREAS for p in flat(items)]
url = lambda page: page.removesuffix("index") if page.endswith("index") else page + "/"
slug = lambda text: re.sub(r"[^a-z0-9가-힣]+", "-", text.lower()).strip("-")
source = lambda page: (HERE / "content" / f"{page}.md").read_text()
title = lambda page: source(page).split("\n", 1)[0].removeprefix("# ")
library = lambda page: page.split("/")[1] if page.startswith("libs/") and page.count("/") == 2 else None
label = lambda page: LABELS.get(page) or ("개요" if library(page) and page.endswith("/index") else title(page))
area_of = lambda page: next(a for a in AREAS if page in flat(a[2]))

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


COPY = '<button type="button" class="copy">복사</button>'


def block(code, lang):
    return f'<div class="code"><div class="code-head"><span>{LANGS[lang][0]}</span>{COPY}</div><pre tabindex="0"><code>{highlight(expand(code), lang)}</code></pre></div>'


def tabs(key, items):
    bar = "".join(f'<button type="button" role="tab" id="{key}-t{i}" aria-controls="{key}-p{i}" aria-selected="{str(i == 0).lower()}"{"" if i == 0 else " tabindex=\"-1\""}>{html.escape(name)}</button>' for i, (name, _, _) in enumerate(items))
    panels = "".join(f'<div role="tabpanel" id="{key}-p{i}" aria-labelledby="{key}-t{i}"{"" if i == 0 else " hidden"}><pre tabindex="0"><code>{highlight(expand(code), lang)}</code></pre></div>' for i, (_, code, lang) in enumerate(items))
    return f'<div class="code" data-sync><div class="code-head"><div role="tablist" aria-label="{html.escape(LANGS[items[0][2]][0])}">{bar}</div>{COPY}</div>{panels}</div>'


def href(target, root):
    page, _, frag = target.partition("#")
    return root + url(page) + (f"#{frag}" if frag else "")


def inline(text, root):
    parts = re.split(r"(`[^`]*`)", text)
    for i, part in enumerate(parts):
        parts[i] = f"<code>{html.escape(part[1:-1])}</code>" if i % 2 else re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(part, quote=False))
    def link(m):
        if m[2].startswith("@"): return f'<a href="{href(m[2][1:], root)}">{m[1]}</a>'
        return f'<a class="ext" href="{m[2]}">{m[1]}</a>'
    return re.sub(r"\[((?:[^\]\[]|\[[^\]]*\])+?)\]\((@[\w/#-]+|https?://[^)]+)\)", link, "".join(parts))


def markdown(text, root):
    out, toc, lines, i, seen = [], [], text.split("\n"), 1, set()
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            group = []
            while i < len(lines) and lines[i].startswith("```"):
                lang, _, name = lines[i][3:].partition(" ")
                if group and not name: break
                end = next(j for j in range(i + 1, len(lines)) if lines[j] == "```")
                group.append((name, "\n".join(lines[i + 1:end]), lang or "text")); i = end + 1
                if not name: break
            out.append(tabs(f"tab{len(out)}", group) if group[0][0] else block(group[0][1], group[0][2])); continue
        if m := re.match(r"(##|###) (.*)", line):
            level, name = len(m[1]), m[2]
            anchor = slug(name)
            while anchor in seen: anchor += "-2"
            seen.add(anchor); toc.append((anchor, name, level))
            out.append(f'<h{level} id="{anchor}">{inline(name, root)}<a class="anchor" href="#{anchor}" aria-label="이 제목 링크">#</a></h{level}>')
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


HEAD_SCRIPT = "<script>try{document.documentElement.dataset.theme=localStorage.getItem('ieum-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}catch{}</script>"
SEARCH_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
THEME_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 0 0 16z" class="fill"/></svg>'


def shell(path, name, description, current, body, root):
    nav = "".join(f'<a href="{root}{url(items[0])}"{" aria-current=\"true\"" if key == current else ""}>{text}</a>' for key, text, items in AREAS)
    return f"""<!DOCTYPE html>
<html lang="ko" data-theme="light">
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
{HEAD_SCRIPT}
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="{root}style.css">
</head>
<body data-root="{root}">
<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="top"><div class="top-in">
<a class="brand" href="{root or './'}">IEUM</a>
<nav id="nav" class="nav" aria-label="주 메뉴">{nav}<a class="ext" href="{REPO}">GitHub</a></nav>
<div class="tools">
<button type="button" class="icon find" aria-haspopup="dialog" aria-label="검색">{SEARCH_ICON}</button>
<button type="button" class="icon theme" aria-label="테마 바꾸기">{THEME_ICON}</button>
<button type="button" class="icon menu" aria-expanded="false" aria-controls="nav" aria-label="메뉴"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
</div>
</div></header>
{body}
<footer class="foot"><div class="foot-in">
<span>IEUM v{VERSION}</span>
<nav aria-label="바닥글"><a href="{root}project/changelog/">변경 기록</a><a href="{root}project/license/">라이선스</a><a class="ext" href="{REPO}">GitHub</a></nav>
</div></footer>
<dialog id="search" aria-label="문서 검색"><div class="search-bar">{SEARCH_ICON}<input id="q" type="search" aria-label="검색어" autocomplete="off" spellcheck="false"><button type="button" class="close">닫기</button></div><ul id="hits"></ul><p id="none" hidden>검색 결과가 없습니다.</p></dialog>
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
            opened = " open" if page in flat(children) else ""
            out.append(f'<li><details{opened}><summary>{name}</summary><ul>{tree(children, page, root)}</ul></details></li>')
        else:
            out.append(f'<li><a href="{root}{url(item)}"{" aria-current=\"page\"" if item == page else ""}>{label(item)}</a></li>')
    return "".join(out)


def crumbs(page, root):
    _, name, items = area_of(page)
    trail = [("IEUM", root or "./")]
    if page != items[0]: trail.append((name, root + url(items[0])))
    lib = library(page)
    if lib and not page.endswith("/index"): trail.append((lib, root + url(f"libs/{lib}/index")))
    here = name if page == items[0] else lib if lib and page.endswith("/index") else label(page)
    links = "".join(f'<li><a href="{h}">{t}</a></li>' for t, h in trail)
    return f'<nav class="crumbs" aria-label="현재 위치"><ol>{links}<li><span aria-current="page">{here}</span></li></ol></nav>'


def doc_page(page):
    key, name, items = area_of(page)
    root = "../" * url(page).count("/")
    content, toc = markdown(source(page), root)
    order = flat(items)
    n = order.index(page)
    turn = "".join(f'<a class="{cls}" href="{root}{url(order[j])}"><small>{text}</small><span>{title(order[j])}</span></a>' for j, cls, text in [(n - 1, "prev", "이전"), (n + 1, "next", "다음")] if 0 <= j < len(order))
    links = "".join(f'<li class="l{level}"><a href="#{a}">{inline(t, root)}</a></li>' for a, t, level in toc)
    rail = f'<aside class="rail" aria-labelledby="rail-h"><h2 id="rail-h">이 문서의 내용</h2><ul>{links}</ul></aside>' if toc else '<aside class="rail"></aside>'
    inner = f'<details class="inline-toc"><summary>이 문서의 내용</summary><ul>{links}</ul></details>' if toc else ""
    lib = library(page)
    body = f"""<div class="layout">
<aside class="side" id="side" aria-label="{name} 목차"><p class="side-title"><a href="{root}{url(items[0])}">{name}</a></p><nav><ul class="tree">{tree(items, page, root)}</ul></nav></aside>
<main id="main" class="content">
<div class="content-head"><button type="button" class="toc-toggle" aria-expanded="false" aria-controls="side">목차</button>{crumbs(page, root)}</div>
<article class="prose"><h1>{inline(title(page), root)}</h1>
{inner}{content}</article>
<p class="edit"><a class="ext" href="{REPO}/blob/web/website/content/{page}.md">GitHub에서 이 문서 고치기</a></p>
<nav class="turn" aria-label="이전 문서와 다음 문서">{turn}</nav></main>
{rail}
</div>"""
    tab = f"{title(page)} · {lib} · IEUM" if lib and not page.endswith("/index") else f"{title(page)} · IEUM"
    write(url(page) + "index.html", shell(url(page), tab, summary(page), key, body, root))


def card(name, links):
    items = "".join(f'<li><a href="{h}">{t}</a></li>' for t, h in links)
    return f'<li class="card"><h3>{name}</h3><ul>{items}</ul></li>'


MOTTO = "".join(f'<span class="line"><span class="cap">{w[0]}</span>{w[1:]}</span>' for w in ["Inspire new ideas,", "Extend the ecosystem,", "Unite through code,", "Move forward together."])


def home():
    p = lambda page, text=None: (text or title(page), url(page))
    install = re.search(r"```cmake\n(.*?)```", source("docs/installation"), re.S)[1].rstrip()
    cards = "".join([
        card("시작하기", [p("docs/index"), p("docs/installation"), p("docs/quick-start"), p("docs/structure")]),
        card("라이브러리", [p("libs/index", "라이브러리 목록"), ("새 라이브러리 만들기", "project/contributing/#새-라이브러리-만들기")]),
        card("프로젝트", [p("project/design-principles"), p("project/quality"), p("project/roadmap"), p("project/changelog"), p("project/contributing"), p("project/license")])])
    lead = "IEUM은 Linux용 C++20 라이브러리 패키지입니다. 필요한 라이브러리만 골라 CMake 타깃으로 링크해 씁니다."
    body = f"""<main id="main" class="home">
<section class="hero"><div class="hero-in">
<div class="hero-text">
<h1 class="motto">{MOTTO}</h1>
<p class="actions"><a class="button primary" href="docs/">시작하기</a><a class="button" href="libs/">라이브러리 보기</a></p>
</div>
{block(install, "cmake")}
</div></section>
<section class="home-docs" aria-labelledby="browse"><h2 id="browse">문서</h2><ul class="cards">{cards}</ul></section>
</main>"""
    write("index.html", shell("", "IEUM", lead, None, body, ""))


def search_index():
    entries = []
    for page in PAGES:
        group = library(page) or area_of(page)[1]
        parts = re.split(r"(?m)^## (.*)$", source(page))
        for heading, text in [("", parts[0].split("\n", 1)[1])] + list(zip(parts[1::2], parts[2::2])):
            plain = re.sub(r"```[\w ]*|\{\{include \w+\}\}|\]\([^)]*\)|[`|*\[#]|---", " ", text)
            entries.append(dict(t=title(page), g=group, h=heading.replace("`", ""), u=url(page) + (f"#{slug(heading)}" if heading else ""), s=" ".join(plain.split())))
    write("search-index.js", "window.SEARCH_INDEX = " + json.dumps(entries, ensure_ascii=False) + ";\n")


shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
home()
for page in PAGES: doc_page(page)
search_index()
for name in ("style.css", "app.js", "favicon.svg"): shutil.copy(HERE / name, OUT / name)
base = "/" + SITE.split("/", 3)[3]
write("404.html", shell("404.html", "페이지를 찾을 수 없음 · IEUM", "페이지를 찾을 수 없음", None, f'<main id="main" class="lost"><h1>페이지를 찾을 수 없어요</h1><p>주소가 바뀌었거나 없는 페이지입니다.</p><p><a class="button primary" href="{base}">처음으로</a></p></main>', base))
urls = [""] + [url(p) for p in PAGES]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
write(".nojekyll", "")
print(len(urls), "pages")
