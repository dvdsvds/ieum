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
        ("project", UI["project"], ["project/index", "project/design-principles", "project/roadmap", "project/changelog", "project/contributing", "project/license"])]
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


MARK = '<svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="8" width="7" height="8" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M9 12h6" stroke="currentColor" stroke-width="1.6"/><rect x="15" y="8" width="7" height="8" fill="var(--accent)"/></svg>'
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
<a class="brand" href="{home}">{MARK}<span>IEUM</span></a>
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
    hero = tabs("빠른 예제", [("main.cpp", "{{include hello}}", "cpp"), ("CMakeLists.txt", install, "cmake"), ("터미널", terminal, "console")])
    examples = tabs("예제", [("라우터", "{{include router}}", "cpp"), ("JSON과 상태", "{{include todos}}", "cpp"), ("WebSocket", "{{include chat}}", "cpp"), ("오프로드", "{{include offload}}", "cpp"), ("HTTP 클라이언트", "{{include client}}", "cpp")])
    p = lambda page: (title(page), url(page))
    cards = "".join([
        card("IEUM 시작하기", [("시작", [p("docs/getting-started"), p("docs/installation")]), ("빠른 시작", [p("docs/quick-start")]), ("튜토리얼", [p("docs/tutorials"), p("docs/examples")])]),
        card("개념", [("개념", [p("docs/core-concepts"), p("docs/architecture"), p("project/design-principles")]), ("문제 해결", [p("docs/troubleshooting")])]),
        card("itda 네트워크", [("레퍼런스", [p("api/http"), p("api/client"), p("api/websocket"), p("api/runtime"), p("api/json"), p("api/tls")])]),
        card("dure 스레드 풀", [("레퍼런스", [p("api/dure")]), ("튜토리얼", [("블로킹 없이 느린 작업 처리", "docs/tutorials/#" + slug("블로킹 없이 느린 작업 처리"))])]),
        card("새 소식", [("릴리스 노트", [p("project/changelog")]), ("계획", [p("project/roadmap")])]),
        card("프로젝트", [("기여", [p("project/contributing"), ("GitHub 저장소", REPO), ("이슈", f"{REPO}/issues")]), ("법적 고지", [p("project/license")])])])
    features = [("HTTP/1.1과 HTTP/2", "경로 매개변수를 쓰는 라우터, 요청과 응답 본문 스트리밍, 파일 제공, 시간·크기·연결 수 제한. HTTP/2는 기본으로 켜져 있습니다.", "api/http"),
                ("WebSocket", "ws와 wss, ping/pong, Origin 검사, 크기 제한, 여러 연결에 보내는 Group.", "api/websocket"),
                ("TLS", "OpenSSL 3 위의 선택 모듈. TLS 1.2와 1.3, SNI, ALPN, 클라이언트 인증서.", "api/tls"),
                ("코루틴과 TCP", "단일 스레드 epoll 루프에서 도는 지연 실행 Task&lt;T&gt; 코루틴, TCP 스트림과 기한.", "api/runtime"),
                ("HTTP 클라이언트와 JSON", "http와 https로 get, post, fetch. 읽을 때 예외를 던지지 않는 Json 값 타입.", "api/client"),
                ("스레드 풀", "dure가 블로킹 작업을 워커에서 실행하고, itda::offload가 코루틴을 원래 루프에서 다시 시작합니다.", "api/dure")]
    feature_list = "".join(f'<li><h3><a href="{url(page)}">{name}</a></h3><p>{text}</p></li>' for name, text, page in features)
    bench, date = bench_rows()
    body = f"""<main id="main" class="home">
<section class="banner"><div class="wrap banner-grid">
<div class="banner-text">
<p class="eyebrow">C++20 · Linux · MIT · v{VERSION}</p>
<h1>IEUM 문서</h1>
<p class="lead">IEUM은 서드파티 의존성 없는 C++20 코루틴 HTTP 서버이자 네트워크 라이브러리입니다. OpenSSL은 TLS에만 씁니다. 핸들러를 작성하고, HTTP와 WebSocket을 서비스하고, 블로킹 작업을 스레드 풀로 넘기는 방법을 알아봅니다.</p>
<p class="actions"><a class="button primary" href="docs/getting-started/">시작하기</a><a class="button ext" href="{REPO}">GitHub에서 보기</a></p>
</div>
{hero}
</div></section>

<section class="wrap block" aria-labelledby="browse"><h2 id="browse" class="sr">문서 둘러보기</h2><ul class="cards">{cards}</ul></section>

<section class="wrap block split" aria-labelledby="about"><div><h2 id="about">IEUM 소개</h2></div><div class="prose">
<p>IEUM은 Linux용 C++20 라이브러리 모음입니다. 이름이 잇다에서 온 <strong>itda</strong>는 TCP, HTTP, WebSocket, TLS, JSON을 다룹니다. 이름이 두레에서 온 <strong>dure</strong>는 스레드 풀입니다. 라이브러리마다 따로 빌드하고 테스트하므로 쓰는 것만 링크하면 됩니다.</p>
<p>작은 C++ 서버도 큰 의존성과 콜백 한 페이지로 시작하는 경우가 많습니다. IEUM은 흔한 경우를 짧게 씁니다. 핸들러는 값을 받아 값을 반환하는 함수입니다. 조회 함수는 복사본을 반환하므로 일반 코드는 요청 안을 가리키는 참조를 갖지 않고, 해석할 수 없는 입력에는 400으로 응답합니다.</p>
<p><a href="project/design-principles/">설계 원칙 읽기</a></p>
</div></section>

<section class="wrap block" aria-labelledby="features"><h2 id="features">기능</h2><ul class="features">{feature_list}</ul></section>

<section class="wrap block" aria-labelledby="examples"><h2 id="examples">예제</h2><p class="intro"><a class="ext" href="{REPO}/tree/main/libs/itda/examples">libs/itda/examples</a>와 튜토리얼의 프로그램입니다. 사이트를 빌드할 때 저장소에서 복사합니다.</p>{examples}</section>

<section class="wrap block split" aria-labelledby="performance"><div><h2 id="performance">성능</h2><p class="intro">HTTP/1.1, 서버 스레드 1개, 연결 64개, {date} 측정.</p></div>
<div><div class="table bench"><table><thead><tr><th scope="col">서버</th><th scope="col"><span class="sr">상대 처리량</span></th><th scope="col">초당 요청</th><th scope="col">p99 (ms)</th></tr></thead><tbody>{bench}</tbody></table></div>
<p class="note">6 vCPU 가상 머신에서 루프백으로 비교했습니다. 실제 네트워크 성능이 아닙니다. itda는 라우터 없이 핸들러를 직접 써서 측정했습니다. <a class="ext" href="{REPO}/blob/main/libs/itda/docs/benchmarks/README.md">측정 방법과 전체 결과</a></p></div></section>

<section class="wrap block split" aria-labelledby="testing"><div><h2 id="testing">테스트</h2></div>
<div><dl class="stats"><div><dt>퍼징 대상</dt><dd>11</dd></div><div><dt>대상별 실행 시간</dt><dd>1시간</dd></div><div><dt>라인 커버리지</dt><dd>92%</dd></div></dl>
<p class="note">파서, 서버 연결 전체, TLS, 클라이언트, 멀티스레드 WebSocket 경로를 AddressSanitizer, UBSan, ThreadSanitizer 아래에서 libFuzzer로 퍼징하고, CI에서도 짧게 돌립니다. 퍼징으로 라이브러리 버그 1건을 찾아 고쳤습니다. <a class="ext" href="{REPO}/blob/main/libs/itda/docs/testing/fuzzing.md">대상, 결과, 다루지 않는 부분</a></p></div></section>

<section class="wrap block split" aria-labelledby="getting-started"><div><h2 id="getting-started">시작하기</h2><p class="intro">FetchContent로 IEUM을 추가하고 위 예제를 빌드합니다.</p></div>
<div class="prose">{block(install, "cmake", "CMakeLists.txt")}{block("cmake -S . -B build && cmake --build build && ./build/app", "sh")}
<p>서버는 127.0.0.1:8080에서 대기합니다. <a href="docs/installation/">다른 설치 방법</a> · <a href="docs/quick-start/">빠른 시작</a></p></div></section>

<section class="wrap block split" aria-labelledby="status"><div><h2 id="status">프로젝트 정보</h2></div>
<dl class="status">
<div><dt>상태</dt><dd>초기 개발 단계, v{VERSION}. API가 바뀔 수 있습니다.</dd></div>
<div><dt>플랫폼</dt><dd>Linux 전용</dd></div>
<div><dt>컴파일러</dt><dd>GCC 13.3, clang 18.1.3에서 확인</dd></div>
<div><dt>빌드</dt><dd>CMake 3.22 이상</dd></div>
<div><dt>라이선스</dt><dd><a href="project/license/">MIT</a></dd></div>
<div><dt>소스</dt><dd><a class="ext" href="{REPO}">저장소</a> · <a href="project/changelog/">변경 기록</a> · <a href="project/roadmap/">로드맵</a></dd></div>
</dl></section>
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
