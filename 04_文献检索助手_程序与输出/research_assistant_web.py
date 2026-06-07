#!/usr/bin/env python3
"""Small local web frontend for Research Assistant Plus."""

from __future__ import annotations

import argparse
import json
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from research_assistant_plus import run_discovery


DEFAULT_QUERY = "V1 V2 V4 visual cortex optogenetic BCI shape color motion"


HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Research Assistant - Person Discovery</title>
  <style>
    :root {
      --bg: #f6f8fb;
      --panel: #ffffff;
      --ink: #202936;
      --muted: #657285;
      --line: #d9e0ea;
      --blue: #3269b8;
      --green: #348b66;
      --orange: #c97731;
      --purple: #7557a8;
      --navy: #22365b;
      --shadow: 0 10px 28px rgba(34, 54, 91, 0.10);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: "Microsoft YaHei", "Segoe UI", Arial, sans-serif;
    }
    header {
      padding: 30px 36px 18px;
      border-bottom: 1px solid var(--line);
      background: linear-gradient(180deg, #ffffff 0%, #f6f8fb 100%);
    }
    .eyebrow {
      color: #2d8a9a;
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0;
      text-transform: uppercase;
    }
    h1 {
      margin: 8px 0 8px;
      font-size: 30px;
      line-height: 1.15;
      letter-spacing: 0;
    }
    .sub {
      max-width: 960px;
      color: var(--muted);
      line-height: 1.6;
      font-size: 14px;
    }
    main { padding: 24px 36px 42px; }
    .search-surface {
      display: grid;
      grid-template-columns: minmax(280px, 1fr) 170px 170px;
      gap: 12px;
      align-items: end;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
      box-shadow: var(--shadow);
    }
    label {
      display: block;
      font-size: 12px;
      font-weight: 800;
      color: var(--muted);
      margin-bottom: 7px;
    }
    input[type="text"], input[type="number"] {
      width: 100%;
      height: 42px;
      border: 1px solid #cbd5e2;
      border-radius: 6px;
      padding: 0 12px;
      font-size: 14px;
      color: var(--ink);
      background: #fbfcfe;
    }
    .toggles {
      display: flex;
      gap: 14px;
      align-items: center;
      flex-wrap: wrap;
      margin-top: 12px;
      color: var(--muted);
      font-size: 13px;
    }
    .toggles input { margin-right: 5px; }
    button {
      height: 42px;
      border: 0;
      border-radius: 6px;
      color: white;
      background: var(--navy);
      font-size: 14px;
      font-weight: 800;
      cursor: pointer;
    }
    button:disabled { opacity: 0.6; cursor: wait; }
    .status {
      margin: 16px 0;
      min-height: 22px;
      color: var(--muted);
      font-size: 13px;
    }
    .outputs {
      display: grid;
      grid-template-columns: repeat(3, minmax(180px, 1fr));
      gap: 12px;
      margin: 12px 0 18px;
    }
    .output {
      background: #eef4f7;
      border: 1px solid #d4e4ea;
      border-radius: 8px;
      padding: 12px;
      font-size: 12px;
      color: var(--muted);
      overflow-wrap: anywhere;
    }
    .output strong {
      display: block;
      color: var(--ink);
      margin-bottom: 4px;
      font-size: 13px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
      gap: 14px;
    }
    .person {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
      box-shadow: var(--shadow);
    }
    .person-top {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: flex-start;
      border-bottom: 1px solid var(--line);
      padding-bottom: 10px;
      margin-bottom: 11px;
    }
    .person h2 {
      margin: 0;
      font-size: 19px;
      letter-spacing: 0;
    }
    .score {
      min-width: 64px;
      text-align: center;
      border-radius: 6px;
      padding: 6px 8px;
      background: #edf2ff;
      color: var(--blue);
      font-weight: 800;
      font-size: 13px;
    }
    .tags {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin: 10px 0;
    }
    .tag {
      border: 1px solid #d7deea;
      background: #f8fafc;
      color: var(--muted);
      border-radius: 5px;
      padding: 3px 6px;
      font-size: 11px;
    }
    .block-title {
      margin-top: 11px;
      font-size: 12px;
      font-weight: 800;
      color: var(--muted);
    }
    p {
      margin: 5px 0 0;
      color: var(--ink);
      line-height: 1.55;
      font-size: 13px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 7px;
      font-size: 12px;
    }
    th, td {
      border-bottom: 1px solid #e5ebf2;
      text-align: left;
      padding: 6px 4px;
      vertical-align: top;
    }
    th { color: var(--muted); font-size: 11px; }
    a { color: var(--blue); text-decoration: none; }
    .error {
      background: #fff6ee;
      border: 1px solid #f4d6b8;
      color: #8a4d16;
      border-radius: 8px;
      padding: 10px 12px;
      margin: 12px 0;
      font-size: 12px;
    }
    @media (max-width: 860px) {
      header, main { padding-left: 18px; padding-right: 18px; }
      .search-surface { grid-template-columns: 1fr; }
      .outputs { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <div class="eyebrow">Research Assistant</div>
    <h1>人物发现 Person Discovery</h1>
    <div class="sub">输入研究方向，系统会扫描本地文献，并可联网检索 Crossref、PubMed、Semantic Scholar，自动补 DOI、年份、期刊、PDF 链接，并生成可放进 PPT 的学术谱系图。</div>
  </header>
  <main>
    <section class="search-surface">
      <div>
        <label for="query">研究方向</label>
        <input id="query" type="text" value="V1 V2 V4 visual cortex optogenetic BCI shape color motion" />
        <div class="toggles">
          <label><input id="online" type="checkbox" />联网补全元数据</label>
          <label><input id="ppt" type="checkbox" checked />生成 PPT 学术谱系图</label>
        </div>
      </div>
      <div>
        <label for="top">人物数量</label>
        <input id="top" type="number" min="4" max="30" value="12" />
      </div>
      <button id="run">发现人物</button>
    </section>
    <div id="status" class="status"></div>
    <div id="errors"></div>
    <div id="outputs" class="outputs"></div>
    <section id="results" class="grid"></section>
  </main>
  <script>
    const $ = (id) => document.getElementById(id);
    const status = $("status");
    const results = $("results");
    const outputs = $("outputs");
    const errors = $("errors");

    function esc(s) {
      return String(s ?? "").replace(/[&<>"']/g, ch => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
      }[ch]));
    }

    function link(label, url) {
      if (!url) return `<span>${esc(label)}</span>`;
      return `<a href="${esc(url)}" target="_blank" rel="noreferrer">${esc(label)}</a>`;
    }

    function render(data) {
      outputs.innerHTML = `
        <div class="output"><strong>Markdown 总览</strong>${esc(data.files.markdown || "")}</div>
        <div class="output"><strong>人物档案目录</strong>${esc(data.files.persons_dir || "")}</div>
        <div class="output"><strong>PPT 文件</strong>${esc(data.files.ppt || "未生成")}</div>
      `;
      errors.innerHTML = "";
      if (data.errors && data.errors.length) {
        errors.innerHTML = `<div class="error">${data.errors.slice(0, 8).map(esc).join("<br>")}</div>`;
      }
      results.innerHTML = data.people.map((p) => {
        const works = (p.works || []).slice(0, 6).map(w => `
          <tr>
            <td>${esc(w.year || "待补")}</td>
            <td>${esc(w.title || "")}</td>
            <td>${esc(w.venue || "待补")}</td>
            <td>${w.doi ? link("DOI", "https://doi.org/" + w.doi) : "待补"}</td>
            <td>${w.pdf_url ? link("PDF", w.pdf_url) : "待找"}</td>
          </tr>
        `).join("");
        return `
          <article class="person">
            <div class="person-top">
              <h2>${esc(p.name)}</h2>
              <div class="score">${esc(p.score)}</div>
            </div>
            <div class="tags">${(p.themes || []).slice(0, 8).map(t => `<span class="tag">${esc(t)}</span>`).join("")}</div>
            <div class="block-title">为什么重要</div>
            <p>${esc(p.why)}</p>
            <div class="block-title">与课题关系</div>
            <p>${esc(p.project_angle)}</p>
            <div class="block-title">代表文献</div>
            <table>
              <thead><tr><th>Year</th><th>Title</th><th>Venue</th><th>DOI</th><th>PDF</th></tr></thead>
              <tbody>${works}</tbody>
            </table>
          </article>
        `;
      }).join("");
    }

    $("run").addEventListener("click", async () => {
      const payload = {
        query: $("query").value.trim(),
        online: $("online").checked,
        make_ppt: $("ppt").checked,
        top_people: Number($("top").value || 12)
      };
      $("run").disabled = true;
      status.textContent = payload.online ? "正在扫描本地文献并联网补全元数据，这一步可能需要几十秒..." : "正在扫描本地文献并生成谱系图...";
      errors.innerHTML = "";
      try {
        const res = await fetch("/api/discover", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Request failed");
        status.textContent = `完成：扫描 ${data.document_count} 个本地文件，发现 ${data.people.length} 位相关人物。`;
        render(data);
      } catch (err) {
        status.textContent = "运行失败";
        errors.innerHTML = `<div class="error">${esc(err.message || err)}</div>`;
      } finally {
        $("run").disabled = false;
      }
    });
  </script>
</body>
</html>
"""


def json_response(handler: BaseHTTPRequestHandler, status: int, payload: dict[str, Any]) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def make_handler(root: Path, out_dir: Path, extra_roots: list[Path] | None = None):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            print(fmt % args)

        def do_GET(self) -> None:
            if self.path not in ("/", "/index.html"):
                json_response(self, 404, {"error": "Not found"})
                return
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:
            if self.path != "/api/discover":
                json_response(self, 404, {"error": "Not found"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                query = (payload.get("query") or DEFAULT_QUERY).strip()
                online = bool(payload.get("online"))
                make_ppt = bool(payload.get("make_ppt", True))
                top_people = int(payload.get("top_people") or 12)
                result = run_discovery(
                    root=root,
                    out_dir=out_dir,
                    query=query,
                    top_people=max(4, min(top_people, 30)),
                    online=online,
                    source_limit=2,
                    title_enrich_limit=1,
                    make_ppt=make_ppt,
                    extra_roots=extra_roots or [],
                )
                files = {
                    "markdown": str(out_dir / "person_discovery_plus.md"),
                    "json": str(out_dir / "person_discovery_plus.json"),
                    "persons_dir": str(out_dir / "persons_plus"),
                    "ppt": result.get("ppt_path", ""),
                }
                json_response(
                    self,
                    200,
                    {
                        "query": result["query"],
                        "root": result["root"],
                        "extra_roots": result.get("extra_roots", []),
                        "document_count": result["document_count"],
                        "online": result["online"],
                        "people": result["people"],
                        "errors": result["errors"],
                        "files": files,
                    },
                )
            except Exception as exc:
                json_response(self, 500, {"error": str(exc)})

    return Handler


def find_port(start: int) -> int:
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError("No available local port found")


def main() -> int:
    parser = argparse.ArgumentParser(description="Research Assistant web frontend")
    parser.add_argument("--root", default=".", help="folder to scan")
    parser.add_argument("--extra-root", action="append", default=[], help="additional folder to scan")
    parser.add_argument("--out", default="literature_assistant_web_output", help="output folder")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    extra_roots = [Path(path).resolve() for path in args.extra_root]
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    port = find_port(args.port)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(root, out_dir, extra_roots))
    print(f"Research Assistant web UI: http://127.0.0.1:{port}", flush=True)
    print(f"Root: {root}", flush=True)
    for extra_root in extra_roots:
        print(f"Extra root: {extra_root}", flush=True)
    print(f"Output: {out_dir}", flush=True)
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
