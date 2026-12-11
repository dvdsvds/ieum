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

LANG = "en"
UI = dict(home="Home", docs="Documentation", api="API Reference", project="Project", search="Search", search_label="Search the documentation", no_hits="No results. Try another word.",
          copy="Copy", copied="Copied", menu="Menu", close="Close", skip="Skip to main content", toc="Table of contents", filter="Filter by title", on_page="In this article",
          prev="Previous", next="Next", edit="Edit on GitHub", article="Article", overview="Overview", theme="Theme", dark="Dark", light="Light",
          lost="Page not found", lost_text="The page you asked for does not exist.", back="Go to the documentation home")

TREE = [("docs", UI["docs"], ["docs/getting-started", "docs/installation", "docs/quick-start", "docs/core-concepts", "docs/architecture", "docs/tutorials", "docs/examples", "docs/troubleshooting"]),
        ("api", UI["api"], ["api/index", ("itda", ["api/http", "api/client", "api/websocket", "api/runtime", "api/json", "api/tls"]), ("dure", ["api/dure"])]),
        ("project", UI["project"], ["project/index", "project/design-principles", "project/roadmap", "project/changelog", "project/contributing", "project/license"])]
TOP = [("docs", UI["docs"], "docs/getting-started"), ("api", UI["api"], "api/index"), ("project", UI["project"], "project/index")]
flat = lambda items: [p for i in items for p in (flat(i[1]) if isinstance(i, tuple) else [i])]
PAGES = [p for _, _, items in TREE for p in flat(items)]

url = lambda page: page.removesuffix("index") if page.endswith("index") else page + "/"
slug = lambda text: re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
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
LANGS = {"cpp": ("C++", CPP), "sh": ("Shell", SHELL), "cmake": ("CMake", CMAKE), "console": ("Terminal", CONSOLE), "text": ("Text", None)}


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
                out.append(f'<h{level} id="{anchor}">{inline(name, root)}<a class="anchor" href="#{anchor}" aria-label="Link to this section">#</a></h{level}>')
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


MARK = '<svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="8" width="7" height="8" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M9 12h6" stroke="currentColor" stroke-width="1.6"/><rect x="15" y="8" width="7" height="8" fill="var(--accent)"/></svg>'
THEME = "<script>document.documentElement.dataset.theme=localStorage.getItem('ieum-theme')||'dark'</script>"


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
<a class="brand" href="{home}">{MARK}<span>IEUM</span></a>
<nav id="nav" class="primary" aria-label="Main">{nav}<a class="ext" href="{REPO}">GitHub</a></nav>
<button type="button" class="find" aria-haspopup="dialog"><span>{UI["search"]}</span><kbd>/</kbd></button>
<button type="button" class="menu" aria-expanded="false" aria-controls="nav">{UI["menu"]}</button>
</div></header>
{body}
<footer class="foot"><div class="wrap">
<div class="foot-links"><a href="{root}docs/getting-started/">{UI["docs"]}</a><a href="{root}api/">{UI["api"]}</a><a href="{root}project/changelog/">Changelog</a><a href="{root}project/license/">License</a><a class="ext" href="{REPO}">GitHub</a></div>
<div class="foot-meta"><label class="theme">{UI["theme"]}<select id="theme"><option value="dark">{UI["dark"]}</option><option value="light">{UI["light"]}</option></select></label><span>IEUM v{VERSION} · MIT License · © 2026 ieum-net contributors</span></div>
</div></footer>
<dialog id="search" aria-label="{UI["search_label"]}"><div class="search-bar"><input id="q" type="search" placeholder="{UI["search_label"]}" aria-label="{UI["search"]}" autocomplete="off" spellcheck="false"><button type="button" class="close">{UI["close"]}</button></div><ul id="hits"></ul><p id="none" hidden>{UI["no_hits"]}</p></dialog>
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
    crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{root}">IEUM</a></li><li><a href="{root}{url(next(t for s, _, t in TOP if s == section))}">{group}</a></li><li><span aria-current="page">{label(page)}</span></li></ol></nav>'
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
<nav class="turn" aria-label="Pages">{turn}</nav></main>
{rail}
</div>"""
    write(url(page) + "index.html", shell(url(page), f"{title(page)} · IEUM", summary(page), section, body, root))


def bench_rows():
    text = (ROOT / "README.md").read_text()
    rows = re.findall(r"^\| ([^|]+?) \| ([\d,]+) \| ([\d.]+) \|$", text, re.M)
    date = re.search(r"measured on (\d{4}-\d{2}-\d{2})", text)[1]
    top = max(int(r.replace(",", "")) for _, r, _ in rows)
    body = "".join(f'<tr{" class=\"self\"" if name == "itda" else ""}><th scope="row">{html.escape(name)}</th><td class="bar"><span style="width:{int(r.replace(",", "")) / top * 100:.1f}%"></span></td><td>{r}</td><td>{p}</td></tr>' for name, r, p in rows)
    return body, date


def card(name, groups):
    inner = "".join(f'<h3>{kind}</h3><ul>' + "".join(f'<li><a href="{href}"{" class=\"ext\"" if href.startswith("http") else ""}>{text}</a></li>' for text, href in links) + "</ul>" for kind, links in groups)
    return f'<li class="card"><h2>{name}</h2>{inner}</li>'


def home():
    install = re.search(r"```cmake\n(.*?)```", source("docs/installation"), re.S)[1].rstrip()
    terminal = "$ cmake -S . -B build && cmake --build build && ./build/app\n$ curl localhost:8080/\nhello\n$ curl localhost:8080/users/7\n{\"id\":7}\n$ curl -i localhost:8080/users/abc\nHTTP/1.1 400 Bad Request"
    hero = tabs("Quick example", [("main.cpp", "{{include hello}}", "cpp"), ("CMakeLists.txt", install, "cmake"), ("Terminal", terminal, "console")])
    examples = tabs("Examples", [("Router", "{{include router}}", "cpp"), ("JSON and state", "{{include todos}}", "cpp"), ("WebSocket", "{{include chat}}", "cpp"), ("Offload", "{{include offload}}", "cpp"), ("HTTP client", "{{include client}}", "cpp")])
    p = lambda page: (title(page), url(page))
    cards = "".join([
        card("Get started with IEUM", [("Get started", [p("docs/getting-started"), p("docs/installation")]), ("Quickstart", [p("docs/quick-start")]), ("Tutorial", [p("docs/tutorials"), p("docs/examples")])]),
        card("Concepts", [("Concept", [p("docs/core-concepts"), p("docs/architecture"), p("project/design-principles")]), ("Troubleshoot", [p("docs/troubleshooting")])]),
        card("itda networking", [("Reference", [p("api/http"), p("api/client"), p("api/websocket"), p("api/runtime"), p("api/json"), p("api/tls")])]),
        card("dure thread pool", [("Reference", [p("api/dure")]), ("Tutorial", [("Slow work without blocking", "docs/tutorials/#slow-work-without-blocking")])]),
        card("What's new", [("Release notes", [p("project/changelog")]), ("Plans", [p("project/roadmap")])]),
        card("Project", [("Contribute", [p("project/contributing"), ("Repository on GitHub", REPO), ("Issues", f"{REPO}/issues")]), ("Legal", [p("project/license")])])])
    features = [("HTTP/1.1 and HTTP/2", "Router with path parameters, streamed request and response bodies, file serving, and limits on time, size and connections. HTTP/2 is on by default.", "api/http"),
                ("WebSocket", "ws and wss with ping/pong, Origin checks, size limits, and Group for sending to many connections.", "api/websocket"),
                ("TLS", "An optional module over OpenSSL 3. TLS 1.2 and 1.3, SNI, ALPN and client certificates.", "api/tls"),
                ("Coroutines and TCP", "Lazy Task&lt;T&gt; coroutines on a single-threaded epoll loop, with TCP streams and deadlines.", "api/runtime"),
                ("HTTP client and JSON", "get, post and fetch over http and https, and a Json value type that never throws on read.", "api/client"),
                ("Thread pool", "dure runs blocking work on workers, and itda::offload resumes the coroutine on its own loop.", "api/dure")]
    feature_list = "".join(f'<li><h3><a href="{url(page)}">{name}</a></h3><p>{text}</p></li>' for name, text, page in features)
    bench, date = bench_rows()
    body = f"""<main id="main" class="home">
<section class="banner"><div class="wrap banner-grid">
<div class="banner-text">
<p class="eyebrow">C++20 · Linux · MIT · v{VERSION}</p>
<h1>IEUM documentation</h1>
<p class="lead">IEUM is a C++20 coroutine HTTP server and networking library with no third-party dependencies. OpenSSL is used only for TLS. Learn how to write handlers, serve HTTP and WebSocket, and move blocking work to a thread pool.</p>
<p class="actions"><a class="button primary" href="docs/getting-started/">Get Started</a><a class="button ext" href="{REPO}">View on GitHub</a></p>
</div>
{hero}
</div></section>

<section class="wrap block" aria-labelledby="browse"><h2 id="browse" class="sr">Browse the documentation</h2><ul class="cards">{cards}</ul></section>

<section class="wrap block split" aria-labelledby="about"><div><h2 id="about">What IEUM is</h2></div><div class="prose">
<p>IEUM is a set of C++20 libraries for Linux. <strong>itda</strong>, from 잇다 (to connect), handles TCP, HTTP, WebSocket, TLS and JSON. <strong>dure</strong>, from 두레 (a village work group), is a thread pool. Each library builds and tests on its own, so you link only what you use.</p>
<p>A small C++ server often starts with a large dependency and a page of callbacks. IEUM keeps the common case short: a handler is a function that takes values and returns a value. Lookups return copies, so ordinary code holds no references into a request, and input that cannot be parsed is answered with 400.</p>
<p><a href="project/design-principles/">Read the design principles</a></p>
</div></section>

<section class="wrap block" aria-labelledby="features"><h2 id="features">Features</h2><ul class="features">{feature_list}</ul></section>

<section class="wrap block" aria-labelledby="examples"><h2 id="examples">Examples</h2><p class="intro">Programs from <a class="ext" href="{REPO}/tree/main/libs/itda/examples">libs/itda/examples</a> and the tutorials, copied from the repository when this site is built.</p>{examples}</section>

<section class="wrap block split" aria-labelledby="performance"><div><h2 id="performance">Performance</h2><p class="intro">HTTP/1.1, one server thread, 64 connections, measured on {date}.</p></div>
<div><div class="table bench"><table><thead><tr><th scope="col">Server</th><th scope="col"><span class="sr">Relative throughput</span></th><th scope="col">Requests/s</th><th scope="col">p99 (ms)</th></tr></thead><tbody>{bench}</tbody></table></div>
<p class="note">Servers compared on a 6-vCPU virtual machine over loopback. This is not real network performance. itda is measured with a direct handler, without the router. <a class="ext" href="{REPO}/blob/main/libs/itda/docs/benchmarks/README.md">Method and full results</a> (Korean)</p></div></section>

<section class="wrap block split" aria-labelledby="testing"><div><h2 id="testing">Testing</h2></div>
<div><dl class="stats"><div><dt>Fuzz targets</dt><dd>11</dd></div><div><dt>Run per target</dt><dd>1 h</dd></div><div><dt>Line coverage</dt><dd>92%</dd></div></dl>
<p class="note">Parsers, whole server connections, TLS, the client and threaded WebSocket paths are fuzzed with libFuzzer under AddressSanitizer, UBSan and ThreadSanitizer, and briefly in CI. The fuzzing found one library bug, which is fixed. <a class="ext" href="{REPO}/blob/main/libs/itda/docs/testing/fuzzing.md">Targets, results and what is not covered</a> (Korean)</p></div></section>

<section class="wrap block split" aria-labelledby="getting-started"><div><h2 id="getting-started">Getting started</h2><p class="intro">Add IEUM with FetchContent, then build the example above.</p></div>
<div class="prose">{block(install, "cmake", "CMakeLists.txt")}{block("cmake -S . -B build && cmake --build build && ./build/app", "sh")}
<p>The server listens on 127.0.0.1:8080. <a href="docs/installation/">Other installation methods</a> · <a href="docs/quick-start/">Quick start</a></p></div></section>

<section class="wrap block split" aria-labelledby="status"><div><h2 id="status">Project information</h2></div>
<dl class="status">
<div><dt>Status</dt><dd>Early development, v{VERSION}. The API may change.</dd></div>
<div><dt>Platform</dt><dd>Linux only</dd></div>
<div><dt>Compilers</dt><dd>Checked with GCC 13.3 and clang 18.1.3</dd></div>
<div><dt>Build</dt><dd>CMake 3.22 or newer</dd></div>
<div><dt>License</dt><dd><a href="project/license/">MIT</a></dd></div>
<div><dt>Source</dt><dd><a class="ext" href="{REPO}">Repository</a> · <a href="project/changelog/">Changelog</a> · <a href="project/roadmap/">Roadmap</a></dd></div>
</dl></section>
</main>"""
    write("index.html", shell("", "IEUM documentation · C++20 coroutine HTTP server and networking library", "IEUM is a C++20 coroutine HTTP server and networking library for Linux, with no third-party dependencies. OpenSSL is used only for TLS.", None, body, ""))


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
