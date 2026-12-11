#!/usr/bin/env python3
# Writes index.html (English) and ko.html (Korean) from one template.
import html
from pathlib import Path

here = Path(__file__).parent
readme = (here.parent / "README.md").read_text()
example = readme.split("```cpp\n", 1)[1].split("```", 1)[0]
cmake = readme.split("```cmake\n", 1)[1].split("```", 1)[0]
repo = "https://github.com/dvdsvds/ieum"

pages = {
    "index.html": dict(
        lang="en", other="ko.html", other_name="한국어",
        title="IEUM: C++20 coroutine HTTP server and networking library",
        lead="A C++20 coroutine HTTP server and networking library with no external dependencies (OpenSSL only for TLS).",
        example="A whole HTTP server", features="Features", install="Install", docs="Documentation", status="Status",
        items=["HTTP/1.1 and HTTP/2 server with router, streaming and file serving", "WebSocket server", "TLS, SNI and client certificates",
               "HTTP client", "JSON", "Thread pool (dure)"],
        need="Save the code above as main.cpp and put this CMakeLists.txt next to it.",
        note="Early development (0.x): the API may change. Linux only. Run it behind a reverse proxy rather than exposing it to the internet.",
        readme="README.md",
    ),
    "ko.html": dict(
        lang="ko", other="index.html", other_name="English",
        title="IEUM: C++20 코루틴 HTTP 서버·네트워크 라이브러리",
        lead="외부 의존성이 없는 C++20 코루틴 HTTP 서버·네트워크 라이브러리입니다. TLS에만 OpenSSL을 사용합니다.",
        example="HTTP 서버 전체 코드", features="기능", install="설치", docs="문서", status="현재 상태",
        items=["HTTP/1.1·HTTP/2 서버: 라우터, 스트리밍, 파일 서빙", "WebSocket 서버", "TLS, SNI, 클라이언트 인증서",
               "HTTP 클라이언트", "JSON", "스레드 풀 (dure)"],
        need="위 코드를 main.cpp로 저장하고, 같은 폴더에 이 CMakeLists.txt를 만드세요.",
        note="개발 초기 단계(0.x)라서 API가 바뀔 수 있습니다. Linux만 지원합니다. 인터넷에 직접 노출하지 말고 리버스 프록시 뒤에서 사용하세요.",
        readme="README.ko.md",
    ),
}

for name, p in pages.items():
    items = "".join(f"<li>{i}</li>" for i in p["items"])
    (here / name).write_text(f"""<!DOCTYPE html>
<html lang="{p['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p['title']}</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><h1>IEUM</h1><nav><a href="{p['other']}">{p['other_name']}</a> <a href="{repo}">GitHub</a></nav></header>
<main>
<p class="lead">{p['lead']}</p>
<h2>{p['example']}</h2>
<pre><code>{html.escape(example)}</code></pre>
<h2>{p['features']}</h2>
<ul>{items}</ul>
<h2>{p['install']}</h2>
<p>{p['need']}</p>
<pre><code>{html.escape(cmake)}</code></pre>
<pre><code>cmake -S . -B build &amp;&amp; cmake --build build &amp;&amp; ./build/app</code></pre>
<h2>{p['docs']}</h2>
<p><a href="{repo}/blob/main/{p['readme']}">README</a> · <a href="{repo}/tree/main/libs/itda/docs">itda</a></p>
<h2>{p['status']}</h2>
<p>{p['note']}</p>
</main>
<footer>MIT License</footer>
</body>
</html>
""")
