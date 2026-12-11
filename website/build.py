#!/usr/bin/env python3
# Builds the static site into _site/ from content/*.md, snippets/ and the repository's examples.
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

# (section title, [pages]) in reading order; a page is the path of its content file
NAV = {"docs": [("Documentation", ["docs/getting-started", "docs/installation", "docs/quick-start", "docs/core-concepts", "docs/architecture", "docs/tutorials", "docs/examples", "docs/troubleshooting"])],
       "api": [("API Reference", ["api/index", "api/http", "api/client", "api/websocket", "api/runtime", "api/json", "api/tls", "api/dure"])],
       "project": [("Project", ["project/index", "project/design-principles", "project/roadmap", "project/changelog", "project/contributing", "project/license"])]}
TOP = [("", "Home", ""), ("docs", "Documentation", "docs/getting-started"), ("api", "API Reference", "api/index"), ("project", "Project", "project/index")]

url = lambda page: page.removesuffix("index") if page.endswith("index") else page + "/"
slug = lambda text: re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
source = lambda page: (HERE / "content" / f"{page}.md").read_text()
title = lambda page: source(page).split("\n", 1)[0].removeprefix("# ")

CPP = re.compile(r'(?P<c>//.*)|(?P<s>"(?:\\.|[^"\\\n])*"|(?<=#include )<[^>\n]+>)|(?P<k>#include|#pragma|\b(?:auto|bool|break|case|catch|char|class|co_await|co_return|const|else|enum|for|if|int|mutable|namespace|return|static|std|struct|template|throw|true|false|try|typename|using|void|while)\b)'
                 r'|(?P<t>\b(?:Async|Task|Response|Request|Router|Json|State|Body|WebSocket|Group|EventLoop|TcpStream|TcpListener|TlsContext|Pool|Options|ClientOptions)\b)|(?P<n>\b\d[\d\'_.]*\b)')
SHELL = re.compile(r"(?P<c>(?<!\S)#.*)|(?P<s>\"[^\"\n]*\"|'[^'\n]*')|(?P<k>(?m:^)(?:cmake|curl|ctest|openssl|git)\b)")
CMAKE = re.compile(r"(?P<c>#.*)|(?P<k>\b(?:cmake_minimum_required|project|include|add_executable|add_subdirectory|target_link_libraries|find_package|set|FetchContent_Declare|FetchContent_MakeAvailable)\b)")
LANGS = {"cpp": ("C++", CPP), "sh": ("Shell", SHELL), "cmake": ("CMake", CMAKE), "text": ("Text", None)}

def highlight(code, lang):
    pattern = LANGS[lang][1]
    if not pattern: return html.escape(code)
    out, last = [], 0
    for m in pattern.finditer(code):
        out += [html.escape(code[last:m.start()]), f'<span class="{m.lastgroup}">{html.escape(m[0])}</span>']
        last = m.end()
    return "".join(out) + html.escape(code[last:])

def block(code, lang):
    code = re.sub(r"\{\{include (\w+)\}\}", lambda m: SNIPPETS[m[1]].read_text().rstrip(), code)
    return f'<figure class="code"><figcaption><span>{LANGS[lang][0]}</span><button type="button" class="copy">Copy</button></figcaption><pre tabindex="0"><code>{highlight(code, lang)}</code></pre></figure>'

def inline(text, root):
    parts = re.split(r"(`[^`]*`)", text)
    for i, part in enumerate(parts):
        if i % 2: parts[i] = f"<code>{html.escape(part[1:-1])}</code>"
        else:
            part = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(part, quote=False))
            parts[i] = part
    text = "".join(parts)
    def link(m):
        href = root + url(m[2][1:]) if m[2].startswith("@") else m[2]
        return f'<a href="{href}">{m[1]}</a>'
    return re.sub(r"\[((?:[^\]\[]|\[[^\]]*\])+?)\]\((@[\w/-]+|https?://[^)]+)\)", link, text)

def markdown(text, root):
    out, toc, lines, i, seen = [], [], text.split("\n"), 0, set()
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            end = next(j for j in range(i + 1, len(lines)) if lines[j] == "```")
            out.append(block("\n".join(lines[i + 1:end]), line[3:] or "text")); i = end + 1; continue
        if m := re.match(r"(#{1,3}) (.*)", line):
            level, name = len(m[1]), m[2]
            if level == 1: out.append(f"<h1>{inline(name, root)}</h1>")
            else:
                anchor = slug(name)
                while anchor in seen: anchor += "-2"
                seen.add(anchor); toc.append((anchor, name, level))
                out.append(f'<h{level} id="{anchor}">{inline(name, root)} <a class="anchor" href="#{anchor}" aria-label="Link to this section">#</a></h{level}>')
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

def shell(page_path, name, description, section, body, root):
    nav = "".join(f'<a href="{root}{url(t) if t else ""}"{" aria-current=page" if s == section else ""}>{label}</a>' for s, label, t in TOP)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{SITE}{page_path}">
<meta property="og:title" content="{html.escape(name)}">
<meta property="og:description" content="{html.escape(description)}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap">
<link rel="stylesheet" href="{root}style.css">
</head>
<body data-root="{root}">
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="wordmark" href="{root or './'}">IEUM</a>
<button type="button" class="menu" aria-expanded="false" aria-controls="nav">Menu</button>
<nav id="nav" aria-label="Main">{nav}<a href="{REPO}">GitHub</a><button type="button" class="find" aria-haspopup="dialog">Search <kbd>/</kbd></button></nav>
</div></header>
{body}
<footer><div class="wrap">
<div><span class="wordmark">IEUM</span><p>C++20 libraries for Linux.<br>MIT license. Copyright 2026 ieum-net contributors.</p></div>
<nav aria-label="Footer"><a href="{root}docs/getting-started/">Documentation</a><a href="{root}api/">API Reference</a><a href="{root}project/changelog/">Changelog</a><a href="{REPO}">GitHub</a></nav>
</div></footer>
<dialog id="search" aria-label="Search the documentation"><input id="q" type="search" placeholder="Search the documentation" aria-label="Search" autocomplete="off"><ul id="hits"></ul><p id="none" hidden>No results. Try another word.</p></dialog>
<script src="{root}search-index.js"></script>
<script src="{root}app.js"></script>
</body>
</html>
"""

def write(path, text):
    (OUT / path).parent.mkdir(parents=True, exist_ok=True)
    (OUT / path).write_text(text)

def doc_page(section, page):
    root = "../" * url(page).count("/")
    content, toc = markdown(source(page), root)
    pages = [p for _, group in NAV[section] for p in group]
    side = "".join(f"<h2>{group}</h2><ul>" + "".join(f'<li><a href="{root}{url(p)}"{" aria-current=page" if p == page else ""}>{"Overview" if p.endswith("index") else title(p)}</a></li>' for p in ps) + "</ul>" for group, ps in NAV[section])
    n = pages.index(page)
    turn = "".join(f'<a class="{cls}" href="{root}{url(pages[j])}"><small>{label}</small>{title(pages[j])}</a>' for j, cls, label in [(n - 1, "prev", "Previous"), (n + 1, "next", "Next")] if 0 <= j < len(pages))
    crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{root or "./"}">Home</a><span>/</span><a href="{root}{url(next(t for s, _, t in TOP if s == section))}">{NAV[section][0][0]}</a><span>/</span><span aria-current="page">{title(page)}</span></nav>'
    right = '<aside class="toc"><h2>On this page</h2>' + "".join(f'<a class="l{level}" href="#{a}">{inline(t, root)}</a>' for a, t, level in toc) + "</aside>" if toc else ""
    body = f"""<div class="wrap doc">
<aside class="side"><details open><summary>{NAV[section][0][0]}</summary><nav aria-label="Section">{side}</nav></details></aside>
<main id="main">{crumbs}<article>{content}</article><nav class="turn" aria-label="Pages">{turn}</nav></main>
{right}
</div>"""
    plain = re.sub(r"[`*]|\[|\]\([^)]*\)", "", next((l for l in re.sub(r"(?s)```.*?```", "", source(page)).split("\n")[1:] if l.strip() and l[0] not in "#|`-"), title(page)))
    write(url(page) + "index.html", shell(url(page), f"{title(page)} · IEUM", plain[:155], section, body, root))

def home():
    hello, install = SNIPPETS["hello"].read_text().rstrip(), re.search(r"```cmake\n(.*?)```", source("docs/installation"), re.S)[1].rstrip()
    features = [("HTTP/1.1 and HTTP/2", "A router, streaming request and response bodies, file serving, and limits on time and size.", "api/http"),
                ("WebSocket", "ws and wss with ping/pong, Origin checks and groups for sending to many connections.", "api/websocket"),
                ("TLS", "An optional module over OpenSSL 3 with SNI and client certificates.", "api/tls"),
                ("Coroutines and TCP", "A single-threaded epoll loop, lazy tasks and TCP streams with deadlines.", "api/runtime"),
                ("HTTP client and JSON", "get, post and fetch, and a JSON value type that never throws on read.", "api/client"),
                ("Thread pool", "dure runs blocking work, and itda::offload brings the result back to the loop.", "api/dure")]
    rows = "".join(f'<li><a href="{url(page)}"><h3>{name}</h3><p>{text}</p></a></li>' for name, text, page in features)
    body = f"""<main id="main">
<section class="wrap hero">
<div><p class="label">C++20 libraries for Linux</p><h1>Servers written as plain functions.</h1>
<p class="lead">IEUM is a networking library, itda, and a thread pool, dure. Handlers take values and return values. No external dependencies, except OpenSSL for TLS.</p>
<p class="actions"><a class="button primary" href="docs/getting-started/">Get Started</a><a class="button" href="{REPO}">View on GitHub</a></p></div>
{block(hello, "cpp")}
</section>
<section class="wrap split"><h2 id="introduction">Introduction</h2><div class="prose">
<p>A small C++ server often starts with a large dependency and a page of callbacks. IEUM aims to make the common case short: write a function, register it, run.</p>
<p>The public API is kept small. Ordinary code does not hold references or pointers into a request, so it has fewer ways to dangle.</p>
<p><a href="project/design-principles/">Design principles</a></p></div></section>
<section class="wrap split"><h2 id="features">Features</h2><ol class="features">{rows}</ol></section>
<section class="wrap split"><h2 id="getting-started">Getting Started</h2><div class="prose">
<p>Add IEUM to your CMakeLists.txt.</p>{block(install, "cmake")}
<p>Build and call the server from the example above.</p>{block("cmake -S . -B build && cmake --build build && ./build/app\n# in another terminal\ncurl localhost:8080/users/7", "sh")}
<p><a href="docs/quick-start/">Read the quick start</a></p></div></section>
<section class="wrap split"><h2 id="status">Project</h2><dl>
<div><dt>Status</dt><dd>Early development, v{VERSION}. The API may change.</dd></div>
<div><dt>Platform</dt><dd>Linux</dd></div>
<div><dt>Compilers</dt><dd>GCC 13.3 and clang 18.1.3 checked</dd></div>
<div><dt>License</dt><dd><a href="project/license/">MIT</a></dd></div>
<div><dt>Source</dt><dd><a href="{REPO}">Repository</a> · <a href="project/changelog/">Changelog</a></dd></div>
</dl></section>
</main>"""
    write("index.html", shell("", "IEUM · C++20 networking and thread pool libraries", "IEUM is a set of C++20 libraries for Linux: itda, a networking library, and dure, a thread pool.", "", body, ""))

def search_index():
    entries = []
    for section in NAV.values():
        for _, pages in section:
            for page in pages:
                parts = re.split(r"(?m)^## (.*)$", source(page))
                for heading, text in [("", parts[0].split("\n", 1)[1])] + list(zip(parts[1::2], parts[2::2])):
                    plain = re.sub(r"```\w*|\{\{include \w+\}\}|\]\([^)]*\)|[`|*\[#]|---", " ", text)
                    entries.append(dict(t=title(page), h=heading.replace("`", ""), u=url(page) + (f"#{slug(heading)}" if heading else ""), s=" ".join(plain.split())))
    write("search-index.js", "window.SEARCH_INDEX = " + json.dumps(entries) + ";\n")

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
home()
for section, groups in NAV.items():
    for _, pages in groups:
        for page in pages: doc_page(section, page)
search_index()
for name in ("style.css", "app.js"): shutil.copy(HERE / name, OUT / name)
base = "/" + SITE.split("/", 3)[3]
write("404.html", shell("404.html", "Page not found · IEUM", "Page not found", None, '<main id="main" class="wrap lost"><h1>Page not found</h1><p><a href="./">Go to the home page</a></p></main>', base).replace('href="./"', f'href="{base}"'))
urls = [""] + [url(p) for g in NAV.values() for _, ps in g for p in ps]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
print(len(urls), "pages")
