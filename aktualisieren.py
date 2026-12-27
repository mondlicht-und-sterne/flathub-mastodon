#!/usr/bin/env python3
"""Builds index.html from mastodon.csv."""
import csv
import json

apps = []
with open("mastodon.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        apps.append({
            "name": row["app_name"],
            "id": row["app_id"],
            "typ": row["typ"],
            "account": row["mastodon"],
        })

apps.sort(key=lambda a: a["name"].lower())

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Flathub Apps with a Mastodon Account</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#0b1020;color:#e8ecf8;font-family:Arial,sans-serif;padding:28px 18px}
.wrap{max-width:900px;margin:auto}
h1{margin:0 0 6px;font-size:32px}
.sub{color:#93a4c4;margin:0 0 20px}
input{width:100%;padding:14px 16px;font-size:17px;border:2px solid #2a3860;border-radius:12px;margin-bottom:14px;background:#121a33;color:#fff}
.filters{display:flex;gap:10px;margin-bottom:18px;flex-wrap:wrap}
button{border:2px solid #2a3860;background:#121a33;color:#e8ecf8;border-radius:999px;padding:9px 18px;font-size:15px;cursor:pointer}
button.active{background:#7c5cff;border-color:#7c5cff;color:#fff;font-weight:bold}
.card{background:#121a33;border:1px solid #24325a;border-radius:16px;padding:18px;margin-bottom:12px;display:flex;justify-content:space-between;gap:16px;align-items:center;flex-wrap:wrap}
.name{font-size:20px;font-weight:bold}
.id{color:#7a89a8;font-size:13px;margin-top:3px}
.account{margin-top:8px}
.account a{color:#a78bfa;text-decoration:none;font-weight:bold}
.tag{display:inline-block;background:#2a2150;color:#c4b5fd;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:bold;margin-left:8px}
.actions{display:flex;gap:8px}
.actions a,.actions button{border:2px solid #2a3860;background:#0b1020;color:#e8ecf8;border-radius:10px;padding:9px 14px;font-size:14px;text-decoration:none;cursor:pointer}
.empty{color:#93a4c4;text-align:center;padding:30px}
</style>
</head>
<body>
<div class="wrap">
<h1>🐘 Flathub Apps with a Mastodon Account</h1>
<p class="sub" id="count"></p>
<input id="search" type="search" placeholder="Search for an app, for example Gajim...">
<div class="filters">
<button data-filter="alle" class="active">All</button>
<button data-filter="App">App accounts only</button>
<button data-filter="Entwickler">Developers only</button>
</div>
<div id="list"></div>
</div>
<script>
const apps=__APPS__;
let filter="alle";
const list=document.getElementById("list"),search=document.getElementById("search");
function profileUrl(a){const p=a.split("@").filter(Boolean);return "https://"+p[1]+"/@"+p[0];}
function render(){
const q=search.value.toLowerCase();
const shown=apps.filter(a=>(filter==="alle"||a.typ===filter)&&(a.name+" "+a.account).toLowerCase().includes(q));
document.getElementById("count").textContent="Showing "+shown.length+" of "+apps.length+" accounts";
list.innerHTML=shown.length?shown.map(a=>`
<div class="card"><div>
<span class="name">${a.name}</span><span class="tag">${a.typ==="Entwickler"?"Developer":a.typ}</span>
<div class="id">${a.id}</div>
<div class="account"><a href="${profileUrl(a.account)}" target="_blank">${a.account}</a></div>
</div><div class="actions">
<button onclick="navigator.clipboard.writeText('${a.account}');this.textContent='Copied!'">Copy</button>
<a href="https://flathub.org/apps/${a.id}" target="_blank">Flathub</a>
</div></div>`).join(""):'<div class="empty">No app found.</div>';
}
search.oninput=render;
document.querySelectorAll(".filters button").forEach(b=>{b.onclick=()=>{
document.querySelectorAll(".filters button").forEach(x=>x.classList.remove("active"));
b.classList.add("active");filter=b.dataset.filter;render();};});
render();
</script>
</body>
</html>
"""

html = html.replace("__APPS__", json.dumps(apps, ensure_ascii=False))

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"Done: {len(apps)} accounts written to index.html.")
