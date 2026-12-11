#!/usr/bin/env python3
# Writes index.html (English) and ko.html (Korean) from one template.
import html, re
from pathlib import Path

here = Path(__file__).parent
readme = (here.parent / "README.md").read_text()
block = lambda lang: readme.split(f"```{lang}\n", 1)[1].split("```", 1)[0].rstrip()
repo = "https://github.com/dvdsvds/ieum"

TOKENS = re.compile(r'(?P<c>(?://|(?<![\w:])# ).*)|(?P<s>"[^"\n]*"|<ieum/[^>\n]*>)|(?P<k>#include|\b(?:namespace|using|int|auto|return|set|project|include|add_executable|target_link_libraries|cmake_minimum_required)\b)|(?P<t>\b(?:Response|Request|Json|Router|FetchContent\w*)\b)|(?P<n>\b\d+(?:\.\d+)*\b)')

def highlight(code):
    out, last = [], 0
    for m in TOKENS.finditer(code):
        out += [html.escape(code[last:m.start()]), f'<span class="{m.lastgroup}">{html.escape(m[0])}</span>']
        last = m.end()
    return "".join(out) + html.escape(code[last:])

def window(title, code):
    return f'<figure class="window"><figcaption><i></i><i></i><i></i><span>{title}</span></figcaption><pre><code>{highlight(code)}</code></pre></figure>'

BENCH = [("itda", 106780), ("Rust hyper", 104639), ("Drogon", 88588), ("Boost.Beast", 69916), ("Go net/http", 45712)]

pages = {
    "index.html": dict(
        lang="en", other="ko.html", other_name="한국어", readme="README.md",
        title="IEUM: C++20 coroutine networking library",
        head="Networking in C++,<br><em>without the ceremony.</em>",
        lead="A C++20 coroutine networking library for Linux. No external dependencies, OpenSSL only for TLS.",
        start="Get started", example="A whole HTTP server in one file", features="What is inside",
        cards=[("HTTP/1.1 · HTTP/2", "Router, streaming bodies and file serving."), ("WebSocket", "ws and wss, ping/pong, broadcast groups."),
               ("TLS", "SNI and client certificates through OpenSSL."), ("TCP", "Write your own protocol with coroutines."),
               ("HTTP client &amp; JSON", "Call other services and read the answer."), ("Thread pool", "dure takes the heavy work off the event loop.")],
        bench="Throughput", bench_note="HTTP/1.1, 1 server thread, 64 connections, loopback on a 6 vCPU VM, 2026-12-10. It compares servers with each other, not real network performance. itda was measured without the router.",
        method="Method and full results", install="Install with CMake", need="Save the example as main.cpp and put this CMakeLists.txt next to it.",
        note="Early development (0.x): the API may change. Linux only. Run it behind a reverse proxy rather than exposing it to the internet.",
    ),
    "ko.html": dict(
        lang="ko", other="index.html", other_name="English", readme="README.ko.md",
        title="IEUM: C++20 코루틴 네트워크 라이브러리",
        head="C++ 네트워크 코드를<br><em>간결하게.</em>",
        lead="Linux용 C++20 코루틴 네트워크 라이브러리입니다. 외부 의존성이 없고, TLS에만 OpenSSL을 사용합니다.",
        start="시작하기", example="파일 하나로 만드는 HTTP 서버", features="제공하는 기능",
        cards=[("HTTP/1.1 · HTTP/2", "라우터, 스트리밍 본문, 파일 서빙."), ("WebSocket", "ws와 wss, ping/pong, 여러 명에게 보내기."),
               ("TLS", "OpenSSL 기반 SNI와 클라이언트 인증서."), ("TCP", "코루틴으로 직접 프로토콜을 만드세요."),
               ("HTTP 클라이언트 · JSON", "다른 서비스를 호출하고 응답을 읽으세요."), ("스레드 풀", "무거운 작업은 dure로 이벤트 루프 밖에서.")],
        bench="처리량", bench_note="HTTP/1.1, 서버 스레드 1개, 연결 64개, vCPU 6개 가상 머신의 loopback에서 2026-12-10에 측정했습니다. 서버끼리 비교한 값이며 실제 네트워크 성능이 아닙니다. itda는 라우터 없이 측정했습니다.",
        method="측정 방법과 전체 결과", install="CMake로 설치", need="예제를 main.cpp로 저장하고, 같은 폴더에 이 CMakeLists.txt를 만드세요.",
        note="개발 초기 단계(0.x)라서 API가 바뀔 수 있습니다. Linux만 지원합니다. 인터넷에 직접 노출하지 말고 리버스 프록시 뒤에서 사용하세요.",
    ),
}

for name, p in pages.items():
    cards = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in p["cards"])
    bars = "".join(f'<li{" class=\"us\"" if n == "itda" else ""}><span>{n}</span><b style="--w:{v / BENCH[0][1]:.3f}"></b><data>{v:,}</data></li>' for n, v in BENCH)
    (here / name).write_text(f"""<!DOCTYPE html>
<html lang="{p['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p['title']}</title>
<meta name="description" content="{p['lead']}">
<link rel="stylesheet" href="style.css">
</head>
<body>
<nav class="wrap"><a class="logo" href="{name}">IEUM</a><span><a href="{p['other']}">{p['other_name']}</a><a href="{repo}">GitHub</a></span></nav>
<main class="wrap">
<header>
<p class="badge">v0.1.2 · C++20 · Linux · MIT</p>
<h1>{p['head']}</h1>
<p class="lead">{p['lead']}</p>
<p class="actions"><a class="button primary" href="#install">{p['start']}</a><a class="button" href="{repo}">GitHub</a></p>
</header>
<section><h2>{p['example']}</h2>{window("main.cpp", block("cpp"))}</section>
<section><h2>{p['features']}</h2><ul class="cards">{cards}</ul></section>
<section><h2>{p['bench']} <small>req/s</small></h2><ul class="bars">{bars}</ul>
<p class="muted">{p['bench_note']} <a href="{repo}/tree/main/libs/itda/docs/benchmarks">{p['method']}</a></p></section>
<section id="install"><h2>{p['install']}</h2><p>{p['need']}</p>{window("CMakeLists.txt", block("cmake"))}{window("shell", "cmake -S . -B build && cmake --build build && ./build/app")}</section>
<aside>{p['note']}</aside>
</main>
<footer class="wrap"><span>MIT License</span><a href="{repo}/blob/main/{p['readme']}">README</a></footer>
</body>
</html>
""")
