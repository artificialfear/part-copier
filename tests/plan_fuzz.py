"""Random sets of parts and random bands: every player must get music (or be listed as having no part), nobody is printed twice on
the same part, and higher chairs get lower part numbers. Run: python3 tests/plan_fuzz.py [tries]"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
JS = r"""(T)=>{ let s=12345; const R=n=>{ s=(s+0x6D2B79F5)|0; let t=Math.imul(s^s>>>15,1|s); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)%n; }, bad={}, add=(k,x)=>{ (bad[k]=bad[k]||{n:0,ex:x}).n++; };
  const ids=INSTR_IDS.filter(i=>!BATTERY.includes(i)&&i!=="Percussion"), keep=S().fallbacks, pl=playerLists; let G={}; playerLists=()=>G;
  for(let t=0;t<T;t++){
    G={}; INSTR_IDS.forEach(i=>G[i]=[]); ids.forEach(i=>{ if(R(3)) G[i]=Array.from({length:R(8)},(_,k)=>i+"#"+(k+1)); });
    state.starts=new Map(); state.numPages=0; let p=1; const used=[];
    ids.forEach(i=>{ if(R(3)===0) return; const n=1+(R(2)?R(4):0); for(let k=1;k<=n;k++){ const also=k===1||used.length? (R(6)===0? [ids[R(ids.length)]].filter(x=>x!==i):[]):[]; state.starts.set(p++,{fam:i,label:i+(n>1?" "+k:""),also}); } used.push(i); });
    if(!state.starts.size) continue; state.numPages=p-1; const o=R(2)?"first":"last"; const was=S().oddTo; S().oddTo=o; const sp=S().spares; S().spares=0;
    let r; try{ r=plan(); }catch(e){ add("crash "+e.message,[]); continue; }
    S().oddTo=was; S().spares=sp;
    const got={}; r.rows.forEach(x=>{ const here=new Set(); x.list.filter(Boolean).forEach(n=>{ if(here.has(n)) add("printed twice on one part",[n,x.label]); here.add(n); (got[n]=got[n]||[]).push(x); }); });
    ids.forEach(i=>{ G[i].forEach(n=>{ if(!got[n] && !r.missing.some(m=>m.id===i&&!m.applied)) add("player silently gets no music",{player:n,parts:r.rows.map(x=>x.label+(x.also.length?" (+"+x.also+")":"")),fallback:S().fallbacks[i]}); });
      const own=r.rows.filter(x=>x.fam===i&&x.nums.length&&!x.also.length); if(own.length>1&&own.every(x=>x.nums.length===1)){ let last=0; G[i].forEach(n=>{ const g=(got[n]||[]).find(x=>x.fam===i); if(g){ if(g.nums[0]<last) add("chair order broken",[n]); last=g.nums[0]; } }); } });
  } playerLists=pl; state.starts=new Map(); state.numPages=0; return bad; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chromium"); p = b.new_page(); errs = []; p.on("pageerror", lambda e: errs.append(str(e))); p.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html"); p.wait_for_timeout(500)
    r = p.evaluate(JS, T)
for k, v in r.items(): print("FAIL", v["n"], k, json.dumps(v["ex"]))
print(T, "random sets,", len(r), "problem(s)", errs[:2]); sys.exit(1 if r or errs else 0)
