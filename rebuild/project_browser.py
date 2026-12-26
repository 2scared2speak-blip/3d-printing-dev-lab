"""Rebuild 3 - Your own small GitHub: browse a local Git project in the browser, read-only.

    python rebuild/project_browser.py .        then open http://127.0.0.1:8090
Shows files, history, changes per commit, and a turning 3D preview of STL files.
"""
import argparse
import base64
import subprocess
from html import escape
from pathlib import Path
from urllib.parse import quote

from flask import Flask, abort

STYLE = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width"><title>Projects</title><style>
body{font:16px/1.5 system-ui;max-width:860px;margin:0 auto;padding:16px;color:#1e293b}
a{color:#1d4ed8;text-decoration:none}pre{background:#f1f5f9;padding:12px;overflow:auto;
border-radius:8px;font-size:13px}li{padding:3px 0}.add{color:#047857}.del{color:#b91c1c}
canvas{width:100%;max-width:560px;background:#f1f5f9;border-radius:8px}</style>
<p><a href="/">Files</a> &nbsp; <a href="/log">History</a></p>"""

VIEW = """<canvas id=c width=560 height=420></canvas><script>
const b=Uint8Array.from(atob("%s"),c=>c.charCodeAt(0)),v=new DataView(b.buffer),n=v.getUint32(80,true),
T=[];let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<n;i++){const t=[];for(let k=0;k<3;k++){
const p=[0,1,2].map(a=>v.getFloat32(84+i*50+12+k*12+a*4,true));p.forEach((x,a)=>{lo[a]=Math.min(lo[a],x);
hi[a]=Math.max(hi[a],x)});t.push(p)}T.push(t)}
const m=lo.map((x,a)=>(x+hi[a])/2),s=320/Math.hypot(...lo.map((x,a)=>hi[a]-x)),g=c.getContext('2d');let w=.6;
function draw(){g.clearRect(0,0,560,420);const C=Math.cos(w),S=Math.sin(w);const P=T.map(t=>{const q=t.map(p=>{
const x=(p[0]-m[0])*s,y=(p[1]-m[1])*s,z=(p[2]-m[2])*s,X=x*C-y*S,Y=x*S+y*C;return[X,-z*.87-Y*-.5*-1,Y*.87-z*.5]});
const u=[0,1,2].map(a=>q[1][a]-q[0][a]),r=[0,1,2].map(a=>q[2][a]-q[0][a]),N=[u[1]*r[2]-u[2]*r[1],
u[2]*r[0]-u[0]*r[2],u[0]*r[1]-u[1]*r[0]],L=Math.abs(N[2])/(Math.hypot(...N)||1);return{q,L,d:q[0][2]+q[1][2]+q[2][2]}})
.sort((a,b)=>b.d-a.d);for(const{q,L}of P){g.beginPath();q.forEach((p,i)=>g[i?'lineTo':'moveTo'](280+p[0],210+p[1]));
g.closePath();g.fillStyle=g.strokeStyle=`hsl(212 55%% ${28+L*45}%%)`;g.fill();g.stroke()}w+=.02;
requestAnimationFrame(draw)}draw()</script>"""


def create_app(repo):
    app = Flask(__name__)

    def git(*args):
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, timeout=30)
        if r.returncode:
            abort(404)
        return r.stdout

    @app.get("/")
    def files():
        names = git("ls-files").decode().splitlines()
        items = "".join(f'<li><a href="/file/{quote(n)}">{escape(n)}</a>' for n in names)
        return f"{STYLE}<h1>{escape(repo.name)}</h1><ul>{items}</ul>"

    @app.get("/file/<path:name>")
    def file(name):
        if name not in git("ls-files").decode().splitlines():      # only files Git tracks
            abort(404)
        data = (repo / name).read_bytes()
        if name.lower().endswith(".stl"):
            shown = VIEW % base64.b64encode(data).decode() if len(data) < 4e6 else "Too large to show"
        elif b"\0" in data[:2000]:
            shown = f"<p>Binary file, {len(data):,} bytes"
        else:
            shown = f"<pre>{escape(data[:200_000].decode('utf-8', 'replace'))}</pre>"
        return f"{STYLE}<h2>{escape(name)}</h2>{shown}"

    @app.get("/log")
    def log():
        rows = [r.split("\t", 2) for r in git("log", "-50", "--format=%h%x09%cr%x09%s").decode().splitlines()]
        return f"{STYLE}<h1>History</h1><ul>" + "".join(
            f'<li><a href="/commit/{h}">{escape(s)}</a> <small>{when}</small>' for h, when, s in rows)

    @app.get("/commit/<ref>")
    def commit(ref):
        if not ref.isalnum():
            abort(404)
        out = []
        for line in git("show", "--stat", "--patch", "--format=%s%n%an, %ad%n", ref, "--").decode(
                "utf-8", "replace").splitlines()[:1500]:
            kind = {"+": "add", "-": "del"}.get(line[:1], "")
            out.append(f'<span class="{kind}">{escape(line)}</span>')
        return STYLE + "<pre>" + "\n".join(out) + "</pre>"
    return app


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", type=Path)
    ap.add_argument("--port", type=int, default=8090)
    a = ap.parse_args()
    create_app(a.repo.resolve()).run(host="127.0.0.1", port=a.port)
