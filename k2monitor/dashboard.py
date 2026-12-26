"""A phone-friendly web page showing the printer. Monitoring only: there are no controls."""
import threading
import time
from collections import deque

from . import status, store


class Poller(threading.Thread):
    """Reads the printer at a steady pace so that ten open browser tabs cost no extra."""

    def __init__(self, cfg):
        super().__init__(daemon=True)
        self.cfg, self.latest, self.graph = cfg, status.empty(), deque(maxlen=360)

    def run(self):
        wait = self.cfg.interval
        while True:
            s = status.collect(self.cfg)
            self.latest = s
            if s["online"]:
                self.graph.append([round(s["time"]), s["nozzle"], s["bed"], s["chamber"]])
                wait = self.cfg.interval
            else:
                wait = min(60, wait * 2)              # back off while the printer is away
            time.sleep(wait)


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>K2 monitor</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}
body{margin:0;padding:16px;font:16px/1.45 system-ui,sans-serif;background:#0f172a;color:#e2e8f0}
main{max-width:640px;margin:auto;display:grid;gap:12px}
section{background:#1e293b;border-radius:12px;padding:14px 16px}
h1{font-size:20px;margin:0}h2{font-size:14px;margin:0 0 8px;color:#94a3b8;font-weight:600}
.row{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap}
.pill{padding:4px 12px;border-radius:99px;background:#334155;font-weight:600}
.pill.on{background:#047857}.pill.bad{background:#b91c1c}
.bar{height:14px;background:#334155;border-radius:7px;overflow:hidden;margin:10px 0}
.bar i{display:block;height:100%;width:0;background:#f59e0b}
.big{font-size:26px;font-weight:700}small{color:#94a3b8}
.slots{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px}
.slot{border:2px solid #334155;border-radius:10px;padding:8px}.slot.use{border-color:#f59e0b}
.dot{display:inline-block;width:16px;height:16px;border-radius:50%;border:1px solid #94a3b8;
vertical-align:-3px;margin-right:6px}canvas{width:100%;height:170px}
#file{overflow-wrap:anywhere}#err{color:#fca5a5}
</style><main>
<div class="row"><h1>K2 monitor</h1><span id="state" class="pill">connecting</span></div>
<section><h2>Current print</h2><div id="file">-</div><div class="bar"><i id="fill"></i></div>
<div class="row"><span class="big" id="pct">-</span><span id="time"></span></div>
<small id="layer"></small><div id="err"></div></section>
<section><h2>Temperatures</h2><div class="row">
<div><div class="big" id="nozzle">-</div><small>nozzle</small></div>
<div><div class="big" id="bed">-</div><small>bed</small></div>
<div><div class="big" id="chamber">-</div><small>chamber</small></div></div>
<canvas id="graph" aria-label="Temperature graph"></canvas>
<small><b style="color:#f59e0b">nozzle</b> &nbsp; <b style="color:#38bdf8">bed</b> &nbsp;
<b style="color:#34d399">chamber</b></small></section>
<section><h2>CFS slots</h2><div class="slots" id="cfs"></div></section>
<section><h2>Recent prints</h2><div id="history"></div></section>
<small id="note"></small></main><script>
const $=id=>document.getElementById(id), put=(id,t)=>{$(id).textContent=t};
const dur=s=>s==null?'-':s>=3600?Math.floor(s/3600)+'h '+Math.floor(s%3600/60)+'m':Math.floor(s/60)+'m';
const deg=(v,t)=>v==null?'n/a':v.toFixed(0)+'\\u00b0'+(t?' / '+t.toFixed(0)+'\\u00b0':'');
let last=null;
function graph(g){const c=$('graph'),r=devicePixelRatio||1,w=c.width=c.clientWidth*r,
h=c.height=c.clientHeight*r,x=c.getContext('2d');x.font=11*r+'px system-ui';
for(const t of[0,100,200,300]){const y=h-8*r-t/300*(h-20*r);x.strokeStyle='#334155';x.beginPath();
x.moveTo(30*r,y);x.lineTo(w,y);x.stroke();x.fillStyle='#94a3b8';x.fillText(t,2,y+4*r)}
['#f59e0b','#38bdf8','#34d399'].forEach((col,k)=>{x.strokeStyle=col;x.lineWidth=2*r;x.beginPath();
let go=false;g.forEach((p,i)=>{if(p[k+1]==null)return;const X=30*r+i/Math.max(1,g.length-1)*(w-32*r),
Y=h-8*r-p[k+1]/300*(h-20*r);go?x.lineTo(X,Y):x.moveTo(X,Y);go=true});x.stroke()})}
function slot(c){const d=document.createElement('div');d.className='slot'+(c.in_use?' use':'');
const dot=document.createElement('span');dot.className='dot';dot.style.background=c.color||'transparent';
const b=document.createElement('b');b.textContent=c.slot;const s=document.createElement('div');
s.textContent=c.loaded?c.material+(c.percent!=null?' \\u00b7 '+c.percent+'%':''):'empty';
const n=document.createElement('small');n.textContent=c.in_use?'in use':c.name;d.append(dot,b,s,n);return d}
async function tick(){try{const r=await(await fetch('/api/status')).json(),s=r.status;
put('state',s.online?s.state:'offline');$('state').className='pill '+(s.error||!s.online?'bad':
s.state==='printing'?'on':'');put('file',s.file||'Nothing printing');
$('fill').style.width=(s.progress||0)+'%';put('pct',s.progress==null?'-':s.progress.toFixed(0)+'%');
put('time',s.file?dur(s.elapsed_s)+' so far, about '+dur(s.remaining_s)+' left':'');
put('layer',s.layers?'Layer '+s.layer+' of '+s.layers:'');put('err',s.error||'');
put('nozzle',deg(s.nozzle,s.nozzle_target));put('bed',deg(s.bed,s.bed_target));put('chamber',deg(s.chamber));
graph(r.graph);$('cfs').replaceChildren(...s.cfs.map(slot));if(!s.cfs.length)put('cfs','No CFS data');
put('note',s.problems.join(' | ')||'Updated '+new Date(s.time*1000).toLocaleTimeString());
if(window.Notification&&Notification.permission==='granted'&&last==='printing'&&s.state==='complete')
new Notification('Print finished',{body:s.file});last=s.state}
catch(e){put('state','no server');$('state').className='pill bad'}}
async function past(){try{const j=await(await fetch('/api/history')).json();
$('history').replaceChildren(...j.map(x=>{const d=document.createElement('div');d.className='row';
const a=document.createElement('span'),b=document.createElement('small');a.textContent=x.file;
b.textContent=x.status+', '+dur(x.print_s);d.append(a,b);return d}));
if(!j.length)put('history','No records yet. Run: python -m k2monitor history')}catch(e){}}
tick();past();setInterval(tick,5000);</script></html>"""


def create_app(cfg, start_polling=True):
    from flask import Flask, jsonify
    app, poller = Flask(__name__), Poller(cfg)
    if start_polling:
        poller.start()
    app.config["poller"] = poller

    @app.get("/")
    def home():
        return PAGE

    @app.get("/api/status")
    def api_status():
        return jsonify(status=poller.latest, graph=list(poller.graph))

    @app.get("/api/history")
    def api_history():
        db = store.connect()
        rows = db.execute("SELECT file,status,print_s FROM job ORDER BY started DESC LIMIT 8")
        return jsonify([dict(r) for r in rows])

    return app


def run(cfg, bind="127.0.0.1", port=8080):
    print(f"Dashboard: http://{'127.0.0.1' if bind == '0.0.0.0' else bind}:{port}   Ctrl+C stops it")
    if bind != "127.0.0.1":
        print("Anyone on this network can now see the page. Never forward this port on a router.")
    create_app(cfg).run(host=bind, port=port, threaded=True)
