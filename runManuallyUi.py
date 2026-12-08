#!/usr/bin/env python3
"""Local, display-only web UI for the complete PySpark manual catalog."""
from __future__ import annotations

import argparse
import json
import threading
import webbrowser
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Sequence
from urllib.parse import urlparse

from pyspark_catalog import GROUPS, CHECKED_AT, validate_catalog
from latest_updates import check_latest_updates

ROOT = Path(__file__).resolve().parent
TITLE = "PySpark Engineering Manual"

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PySpark Engineering Manual</title>
<style>
:root{color-scheme:dark;--bg:#0b1220;--panel:#121c2e;--line:#2b3b55;--text:#e7edf7;--muted:#9fb0ca;--accent:#65b8ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,sans-serif}
header{position:sticky;top:0;z-index:2;background:#0b1220ef;border-bottom:1px solid var(--line);padding:.8rem max(1rem,4vw)}
.bar,.actions,.labels{display:flex;gap:.65rem;align-items:center;flex-wrap:wrap}.bar{justify-content:space-between}
button,input,select{font:inherit;border:1px solid var(--line);border-radius:.45rem;background:var(--panel);color:var(--text);padding:.5rem .7rem}
button{cursor:pointer}button:hover,button:focus{border-color:var(--accent)}main{max-width:1180px;margin:auto;padding:1.5rem}
.notice{color:var(--muted);margin:.25rem 0 1.25rem}.controls{display:grid;grid-template-columns:minmax(15rem,1fr) minmax(12rem,18rem);gap:.75rem;margin-bottom:1rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem}.card{border:1px solid var(--line);background:var(--panel);border-radius:.7rem;padding:1rem}
.card h2,.card h3{margin:.1rem 0 .45rem}.card button{margin-top:.7rem}.topic{cursor:pointer}.muted{color:var(--muted)}.pill{border:1px solid var(--line);border-radius:999px;padding:.12rem .5rem;font-size:.82rem;color:var(--muted)}
.detail{max-width:900px}.field{margin:1rem 0}.field h3{margin:0 0 .3rem;font-size:1rem;color:var(--accent)}.field p{margin:0;white-space:pre-wrap}
pre{overflow:auto;background:#080d17;border:1px solid var(--line);border-radius:.55rem;padding:1rem;white-space:pre}.code-head{display:flex;justify-content:space-between;align-items:center;gap:1rem}
a{color:var(--accent)}#status{min-height:1.5rem;color:var(--muted)}.hidden{display:none}
</style>
</head>
<body>
<header><div class="bar">
  <strong id="page-title">PySpark Engineering Manual</strong>
  <div class="actions"><button id="latest">Latest Updates</button><button id="back">← Back</button><button id="home">Home</button><button id="quit">Quit server</button></div>
</div></header>
<main>
  <p class="notice">Display only. This UI reads the local catalog and never runs Spark, cloud commands, databases, or other example code.</p>
  <div id="catalog-view">
    <div class="controls"><input id="search" type="search" placeholder="Search every topic field…"><select id="filter" aria-label="Filter by group"><option value="">All groups</option></select></div>
    <div id="results" class="grid"></div>
  </div>
  <section id="detail-view" class="hidden detail"></section>
  <div id="status" role="status"></div>
  <dialog id="latest-dialog"><h2>Latest Updates</h2><p id="latest-summary" class="muted"></p><div id="latest-results"></div><button id="latest-close">Close</button></dialog>
</main>
<script>
let catalog={groups:[]};
const esc=value=>String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const norm=value=>String(value??"").toLowerCase();
const fieldLabels={concept:"What it is",use_when:"When to use it",architecture:"How it works",steps:"How to use it",requirements:"Requirements",cautions:"Safety / cautions",source:"Source",example_language:"Language",example:"Example (display only)"};
function topicHash(group,topic){return `#group=${encodeURIComponent(group)}&topic=${encodeURIComponent(topic)}`}
function renderHome(){
  document.title="PySpark Engineering Manual"; document.querySelector("#page-title").textContent="PySpark Engineering Manual";
  document.querySelector("#catalog-view").classList.remove("hidden"); document.querySelector("#detail-view").classList.add("hidden");
  const q=norm(document.querySelector("#search").value), group=document.querySelector("#filter").value;
  const matches=[];
  for(const g of catalog.groups){
    if(group&&group!==g.group_id)continue;
    for(const t of g.topics) if(!q||norm(JSON.stringify({group:g.group_id,title:g.title,summary:g.summary,topic:t})).includes(q)) matches.push({g,t});
  }
  document.querySelector("#results").innerHTML=matches.length?matches.map(({g,t})=>
    `<article class="card topic" data-group="${esc(g.group_id)}" data-topic="${esc(t.topic_id)}" tabindex="0"><div class="labels"><span class="pill">${esc(g.title)}</span></div><h3>${esc(t.title)}</h3><p class="muted">${esc(t.concept)}</p><button>Open complete topic</button></article>`).join(""):"<p>No topics match this search.</p>";
  document.querySelectorAll(".topic").forEach(el=>{
    const open=()=>location.hash=topicHash(el.dataset.group,el.dataset.topic).slice(1);
    el.addEventListener("click",open); el.addEventListener("keydown",e=>{if(e.key==="Enter")open()});
  });
}
function findTopic(){
  const p=new URLSearchParams(location.hash.slice(1));
  const g=catalog.groups.find(x=>x.group_id===p.get("group"));
  const t=g?.topics.find(x=>x.topic_id===p.get("topic"));
  return {g,t};
}
async function copy(text,button){
  try{await navigator.clipboard.writeText(text);button.textContent="Copied"}catch(_){button.textContent="Copy unavailable"}
  setTimeout(()=>button.textContent="Copy snippet",1200);
}
function renderDetail(g,t){
  document.querySelector("#catalog-view").classList.add("hidden");const out=document.querySelector("#detail-view");out.classList.remove("hidden");
  document.title=`${t.title} — PySpark Manual`;document.querySelector("#page-title").textContent=t.title;
  const fields=Object.keys(fieldLabels).filter(k=>k!=="example").map(k=>{
    const value=k==="steps"?t.steps.map((s,i)=>`${i+1}. ${s}`).join("\n"):t[k];
    return `<div class="field"><h3>${esc(fieldLabels[k])}</h3><p>${esc(value)}</p></div>`;
  }).join("");
  out.innerHTML=`<a href="#" id="group-home">All topics</a><div class="labels"><span class="pill">${esc(g.title)}</span><span class="pill">${esc(t.group)}</span></div><h1>${esc(t.title)}</h1><p class="muted">${esc(g.summary)}</p><div class="field"><h3>Stable identifiers</h3><p>Group: ${esc(g.group_id)}\nTopic: ${esc(t.topic_id)}\nCatalog checked: ${esc(catalog.checked_at)}</p></div>${fields}<div class="field"><div class="code-head"><h3>${esc(fieldLabels.example)} · ${esc(t.example_language)}</h3><button id="copy">Copy snippet</button></div><pre><code>${esc(t.example)}</code></pre></div>`;
  document.querySelector("#copy").addEventListener("click",e=>copy(t.example,e.currentTarget));
}
function route(){const {g,t}=findTopic();if(g&&t)renderDetail(g,t);else{history.replaceState(null,"",location.pathname);renderHome()}}
document.querySelector("#search").addEventListener("input",renderHome);
document.querySelector("#filter").addEventListener("change",renderHome);
document.querySelector("#home").addEventListener("click",()=>{location.hash=""});
document.querySelector("#back").addEventListener("click",()=>history.length>1?history.back():location.hash="");
document.querySelector("#quit").addEventListener("click",async()=>{const r=await fetch("/quit",{method:"POST"});document.querySelector("#status").textContent=r.ok?"Server stopping. You can close this tab.":"Could not stop the server."});
document.querySelector("#latest-close").addEventListener("click",()=>document.querySelector("#latest-dialog").close());
document.querySelector("#latest").addEventListener("click",async()=>{
  const dialog=document.querySelector("#latest-dialog"),summary=document.querySelector("#latest-summary"),results=document.querySelector("#latest-results");
  summary.textContent="Checking a bounded set of official sources…";results.textContent="";dialog.showModal();
  try{
    const response=await fetch("/api/latest");if(!response.ok)throw Error("updates unavailable");const value=await response.json();
    summary.textContent=`${value.label} — checked ${value.checked_at}. No release or feature claim is inferred from a failed check.`;
    results.innerHTML=value.updates.map(item=>`<article class="field"><h3>${esc(item.title)} · ${esc(item.status)}</h3><p><strong>What changed:</strong> ${esc(item.what_changed)}</p><p><strong>Why it matters:</strong> ${esc(item.why)}</p><p><strong>Learn next:</strong> ${esc(item.learn_next)}</p><p><a href="${esc(item.url)}" target="_blank" rel="noreferrer">${esc(item.url)}</a></p></article>`).join("");
  }catch(error){summary.textContent=error.message}
});
window.addEventListener("hashchange",route);
fetch("/api/catalog").then(r=>{if(!r.ok)throw Error("catalog unavailable");return r.json()}).then(data=>{
  catalog=data; const select=document.querySelector("#filter");
  select.insertAdjacentHTML("beforeend",catalog.groups.map(g=>`<option value="${esc(g.group_id)}">${esc(g.title)} (${g.topics.length})</option>`).join(""));
  route();
}).catch(e=>document.querySelector("#status").textContent=e.message);
</script>
</body></html>"""


def build_catalog() -> dict[str, Any]:
    validate_catalog()
    return {
        "title": TITLE,
        "checked_at": CHECKED_AT,
        "groups": [
            {
                "group_id": group.group_id,
                "title": group.title,
                "summary": group.summary,
                "topics": [asdict(topic) for topic in group.topics],
            }
            for group in GROUPS
        ],
    }


class ManualUiHandler(BaseHTTPRequestHandler):
    server: "ManualUiServer"

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
        path = urlparse(self.path).path
        if path in {"/", "/index.html"}:
            self._send(200, "text/html; charset=utf-8", PAGE.encode())
        elif path == "/api/catalog":
            body = json.dumps(self.server.catalog, ensure_ascii=False).encode()
            self._send(200, "application/json; charset=utf-8", body)
        elif path == "/api/latest":
            body = json.dumps(check_latest_updates(), ensure_ascii=False).encode()
            self._send(200, "application/json; charset=utf-8", body)
        else:
            self._send(404, "application/json; charset=utf-8", b'{"error":"not found"}')

    def do_POST(self) -> None:  # noqa: N802 - stdlib handler API
        if urlparse(self.path).path != "/quit":
            self._send(404, "application/json; charset=utf-8", b'{"error":"not found"}')
            return
        self._send(200, "application/json; charset=utf-8", b'{"status":"stopping"}')
        threading.Thread(target=self.server.shutdown, daemon=True).start()

    def log_message(self, format: str, *args: object) -> None:
        return


class ManualUiServer(ThreadingHTTPServer):
    def __init__(self, address: tuple[str, int], catalog: dict[str, Any]) -> None:
        super().__init__(address, ManualUiHandler)
        self.catalog = catalog


def create_server(host: str = "127.0.0.1", port: int = 8765) -> ManualUiServer:
    return ManualUiServer((host, port), build_catalog())


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)
    server = create_server(args.host, args.port)
    host, port = server.server_address[:2]
    url = f"http://{host}:{port}/"
    print(f"{TITLE}: {url}")
    print("Display only; press Ctrl+C to stop, or use Quit server.")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
