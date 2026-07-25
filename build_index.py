#!/usr/bin/env python3
"""ChatGPT Archive Index Builder — no external dependencies."""
import json, re, sys
from pathlib import Path

ARCHIVE = Path(__file__).resolve().parent

def parse_md(fp):
    try:
        raw = fp.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"  skip {fp.name}: {exc}", file=sys.stderr)
        return None
    m = re.search(r"^#\s+(.+)$", raw, re.M)
    title = m.group(1).strip() if m else fp.stem
    m = re.match(r"(\d{4}-\d{2}-\d{2})", fp.name)
    date = m.group(1) if m else "0000-00-00"
    parts = re.split(r"(?im)^###[ \t]+(USER|ASSISTANT)\b.*$", raw)
    bodies = []
    for i in range(1, len(parts), 2):
        if i + 1 < len(parts):
            b = parts[i + 1].strip()
            if b:
                bodies.append(b)
    return {
        "title": title,
        "date": date,
        "file": fp.name,
        "msg": len(bodies),
        "text": "\n\n".join(bodies),
    }

def main():
    if not ARCHIVE.is_dir():
        sys.exit(f"Not found: {ARCHIVE}")
    # Conversation exports are date-prefixed ("YYYY-MM-DD Title.md"). This also
    # excludes project meta files like CLAUDE.md / README.md that share the folder.
    files = sorted(f for f in ARCHIVE.glob("*.md")
                   if not f.name.startswith("_") and re.match(r"\d{4}-\d{2}-\d{2} ", f.name))
    print(f"Parsing {len(files)} files…")
    convs, total_msg = [], 0
    for i, fp in enumerate(files):
        if i and i % 100 == 0:
            print(f"  {i}/{len(files)}")
        c = parse_md(fp)
        if c:
            convs.append(c)
            total_msg += c["msg"]
    print(f"  {len(convs)} conversations · {total_msg} messages")
    idx = ARCHIVE / "_search_index.json"
    idx.write_text(json.dumps(convs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"  _search_index.json  {idx.stat().st_size / 1e6:.1f} MB")
    (ARCHIVE / "_INDEX.html").write_text(build_html(), encoding="utf-8")
    print("  _INDEX.html written\nDone.")

CSS = """
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
[hidden]{display:none!important}
#errbar{position:fixed;top:0;left:0;right:0;z-index:99999;background:#b00020;color:#fff;
        font:13px/1.5 -apple-system,BlinkMacSystemFont,monospace;padding:11px 16px;
        white-space:pre-wrap;word-break:break-word;box-shadow:0 2px 10px rgba(0,0,0,.35)}
#dbg{position:fixed;bottom:0;right:0;max-width:48ch;max-height:55vh;overflow:auto;z-index:99998;
     margin:0;background:rgba(0,0,0,.86);color:#3f3;font:11px/1.45 'SF Mono',Menlo,monospace;
     padding:8px 11px;white-space:pre-wrap;border-top-left-radius:7px}
:root{
  --sb-w:370px;--acc:#10a37f;
  --sb-bg:#161616;--sb-bdr:#272727;--sb-hov:#1f1f1f;--sb-sel:#163028;
  --txt:#111;--muted:#777;--bg:#f4f3ef;
  --mk-bg:#ffe566;--mk-fg:#111;--r:7px;
}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,sans-serif;
     background:var(--bg);color:var(--txt);height:100vh;overflow:hidden}
#app{display:flex;height:100vh}
#sidebar{width:var(--sb-w);flex-shrink:0;background:var(--sb-bg);
         color:#ccc;display:flex;flex-direction:column;
         border-right:1px solid var(--sb-bdr);overflow:hidden}
#sh{padding:14px 12px 10px;border-bottom:1px solid var(--sb-bdr);flex-shrink:0}
h1{font-size:13.5px;font-weight:700;color:#fff;letter-spacing:.02em;margin-bottom:3px}
#stats{font-size:11px;color:var(--muted);margin-bottom:10px}
#q{width:100%;background:#222;border:1px solid #333;border-radius:6px;
   padding:8px 10px;color:#eee;font-size:13px;outline:none;transition:border-color .15s}
#q:focus{border-color:var(--acc)}
#q::placeholder{color:#444}
#sb{display:flex;align-items:center;gap:5px;margin-top:8px;font-size:11px;color:var(--muted)}
.s{background:none;border:1px solid #333;border-radius:4px;color:#888;
   font-size:11px;padding:2px 7px;cursor:pointer;transition:all .15s}
.s:hover,.s.on{border-color:var(--acc);color:var(--acc);background:rgba(16,163,127,.1)}
#cats{display:flex;flex-wrap:wrap;gap:4px;margin-top:9px}
.cat{background:none;border:1px solid #2e2e2e;border-radius:11px;color:#777;
     font-size:10.5px;padding:2px 9px;cursor:pointer;transition:all .15s;white-space:nowrap}
.cat:hover,.cat.on{border-color:var(--acc);color:var(--acc);background:rgba(16,163,127,.1)}
#list{flex:1;overflow-y:auto;list-style:none;padding:3px 0}
#list::-webkit-scrollbar{width:4px}
#list::-webkit-scrollbar-thumb{background:#2e2e2e;border-radius:2px}
.ci{padding:9px 12px;padding-right:52px;position:relative;cursor:pointer;
    border-bottom:1px solid var(--sb-bdr);transition:background .08s}
.ci:hover{background:var(--sb-hov)}
.ci.on{background:var(--sb-sel)}
.ct{font-size:12.5px;font-weight:600;color:#ddd;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:2px}
.cm{font-size:10.5px;color:var(--muted);margin-bottom:3px}
.cs{font-size:11.5px;color:#777;line-height:1.4;
    display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.cs mark{background:var(--mk-bg);color:var(--mk-fg);border-radius:2px;padding:0 1px}
.del{position:absolute;right:8px;top:50%;transform:translateY(-50%);
     background:none;border:1px solid #3a3a3a;color:#666;font-size:17px;line-height:1;
     cursor:pointer;padding:5px 9px;border-radius:5px;
     opacity:0.35;transition:opacity .15s,color .15s,background .15s,border-color .15s}
.ci:hover .del{opacity:1}
.del:hover{color:#e55;border-color:#a33;background:rgba(220,60,60,.14)}
.del.ask{opacity:1;color:#fff;background:#c0392b;border-color:#c0392b;
         font-size:10px;padding:5px 7px;font-weight:700;letter-spacing:.02em}
#nr{padding:12px;font-size:13px;color:var(--muted)}
#detail{flex:1;overflow-y:auto;background:var(--bg);padding:28px 36px;scroll-behavior:auto}
#detail::-webkit-scrollbar{width:5px}
#detail::-webkit-scrollbar-thumb{background:#ccc;border-radius:3px}
#ph{display:flex;align-items:center;justify-content:center;
    height:100%;color:var(--muted);font-size:14px}
#dc{max-width:780px;margin:0 auto}
.dh{margin-bottom:22px;padding-bottom:14px;border-bottom:1px solid #ddd}
.dt{font-size:18px;font-weight:700;margin-bottom:3px}
.dm{font-size:12px;color:var(--muted)}
.msg{margin-bottom:12px;padding:13px 15px;border-radius:var(--r);border:1px solid #e4e4e4;line-height:1.65}
.msg.user{background:#eef1ff}
.msg.assistant{background:#fff}
.msg.tool{background:#f7f7f3;border-color:#e4e4dc}
.mb img{max-width:100%;max-height:500px;object-fit:contain;border-radius:6px;margin:8px 0;display:block;cursor:zoom-in}
.mr{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);margin-bottom:7px}
.mb{font-size:13.5px;color:var(--txt);white-space:pre-wrap;word-break:break-word}
.mb code{background:#f0f0ee;border-radius:3px;padding:1px 4px;
         font-family:'SF Mono',Menlo,monospace;font-size:12.5px}
.mb pre{background:#1e1e1e;color:#d4d4d4;border-radius:6px;padding:13px;
        overflow-x:auto;margin:8px 0;font-family:'SF Mono',Menlo,monospace;font-size:12.5px;white-space:pre}
.mb pre code{background:none;padding:0;color:inherit}
.mb mark{background:var(--mk-bg);color:var(--mk-fg);border-radius:2px;padding:0 1px}
"""

JS = r"""
'use strict';
let DB=[],sk='date',q='',af=null,activeCat=null;
const el=id=>document.getElementById(id);
const Q=el('q'),List=el('list'),Stats=el('stats'),Ph=el('ph'),Dc=el('dc'),Nr=el('nr');

const CATS=[
  {k:'finance',  l:'Finance',  w:['finance','tax','fiscal','accounting','invoice','vat','revenue','profit','budget','expense','salary','investment','bank','loan','credit','mortgage','payment','crypto','shares','dividend','portfolio','irs','saft']},
  {k:'property', l:'Property', w:['property','apartment','house','rent','lease','renovation','construction','building','landlord','tenant','airbnb','condo','real estate','square meter','conveyancing','deed','notary','floor plan','habitação','imóvel','arrendamento']},
  {k:'legal',    l:'Legal',    w:['legal','contract','law','court','permit','regulation','compliance','clause','agreement','lawyer','attorney','visa','residency','aima','imt','irc','imi','nif','statute','liability']},
  {k:'travel',   l:'Travel',   w:['travel','trip','holiday','flight','hotel','destination','airport','visa','sardinia','barcelona','lisbon','portugal','spain','france','italy','hong kong','ferry','itinerary','airbnb stay','road trip']},
  {k:'design',   l:'Design',   w:['design','interior','furniture','colour','color','style','architecture','material','decor','aesthetic','brand','logo','typography','ux','ui','mockup','layout','palette','font']},
  {k:'tech',     l:'Tech',     w:['code','python','javascript','api','script','html','css','database','programming','software','github','claude','chatgpt','ai','server','function','bug','json','regex','sql','bash','terminal']},
  {k:'food',     l:'Food',     w:['food','recipe','restaurant','cook','eat','drink','wine','beer','coffee','cuisine','meal','diet','nutrition','sauce','hot sauce','salsa','ingredient','menu']},
  {k:'health',   l:'Health',   w:['health','medical','doctor','symptom','medicine','exercise','fitness','mental','sleep','stress','pain','treatment','therapy','supplement','diet','wellbeing']},
  {k:'business', l:'Business', w:['business','company','startup','strategy','marketing','sales','client','customer','product','service','revenue','growth','team','operations','pricing','pitch','proposal','competitor']},
  {k:'writing',  l:'Writing',  w:['write','email','draft','document','letter','report','essay','content','copy','proposal','presentation','summary','translate','edit','proofread','caption','post']},
  {k:'family',   l:'Personal', w:['family','child','kids','parent','relationship','friend','personal','home','birthday','wedding','gift','dog','pet','holiday']},
];

function tagConv(c){
  const blob=((c.title||'')+' '+(c.text||'')).toLowerCase();
  c._cats=new Set();
  CATS.forEach(cat=>{ if(cat.w.some(w=>blob.includes(w))) c._cats.add(cat.k); });
}

// ?debug \u2192 dump load stages on screen; any failure \u2192 loud red banner, never the grey stats line.
const DEBUG=/[?&]debug\b/.test(location.search);
function dbg(s){if(!DEBUG)return;let p=el('dbg');if(!p){p=document.createElement('pre');p.id='dbg';document.body.appendChild(p);}p.textContent+=s+'\n';}
function fail(stage,e){
  const m=stage+(e?': '+(e.stack||e):'');
  console.error(m);
  let b=el('errbar');if(!b){b=document.createElement('div');b.id='errbar';document.body.appendChild(b);}
  b.textContent='\u26a0 '+m;b.hidden=false;
  dbg('FAIL '+m);
}

async function init(){
  dbg('fetch _search_index.json');
  let r;
  try{r=await fetch('_search_index.json');}
  catch(e){return fail('Could not reach the server. Open via http://localhost:8765/_INDEX.html (not file://) and check serve.py is running',e);}
  if(!r.ok){return fail('HTTP '+r.status+' loading _search_index.json',null);}
  dbg('HTTP '+r.status+' \u00b7 parsing JSON');
  let data;
  try{data=await r.json();}
  catch(e){return fail('Index JSON failed to parse (truncated or corrupt)',e);}
  if(!Array.isArray(data)){return fail('Index is not an array (got '+typeof data+')',null);}
  DB=data;
  dbg(DB.length+' records parsed');
  try{
    DB.forEach(c=>{c._tl=(c.text||'').toLowerCase();c._nl=(c.title||'').toLowerCase();tagConv(c);});
    const tm=DB.reduce((s,c)=>s+(c.msg||0),0);
    Stats.textContent=DB.length.toLocaleString()+' conversations \u00b7 '+tm.toLocaleString()+' messages';
    buildCatBar();
    renderList();
    dbg('rendered \u00b7 list children='+List.children.length);
  }catch(e){return fail('Render failed',e);}
}

function buildCatBar(){
  const bar=el('cats');
  CATS.forEach(cat=>{
    const n=DB.filter(c=>c._cats.has(cat.k)).length;
    if(!n) return;
    const b=document.createElement('button');
    b.className='cat';b.dataset.c=cat.k;
    b.textContent=cat.l+' '+n;
    bar.appendChild(b);
  });
  bar.querySelectorAll('.cat').forEach(b=>b.addEventListener('click',()=>{
    activeCat=(b.classList.contains('on'))?null:b.dataset.c;
    bar.querySelectorAll('.cat').forEach(x=>x.classList.toggle('on',x.dataset.c===activeCat));
    {const _a=el('allcat');if(_a)_a.classList.toggle('on',!activeCat);}
    renderList();
  }));
  if(el('allcat'))el('allcat').addEventListener('click',()=>{
    activeCat=null;
    bar.querySelectorAll('.cat').forEach(x=>x.classList.remove('on'));
    el('allcat').classList.add('on');
    renderList();
  });
}

let timer;
Q.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(()=>{q=Q.value.trim();renderList();},130);});

document.querySelectorAll('.s').forEach(b=>b.addEventListener('click',()=>{
  sk=b.dataset.s;
  document.querySelectorAll('.s').forEach(x=>x.classList.toggle('on',x===b));
  renderList();
}));

function getMatches(){
  let arr=activeCat?DB.filter(c=>c._cats.has(activeCat)):[...DB];
  if(!q) return arr;
  const ql=q.toLowerCase();
  return arr.filter(c=>c._tl.includes(ql)||c._nl.includes(ql));
}

function getSorted(arr){
  return [...arr].sort((a,b)=>{
    if(sk==='date')  return b.date<a.date?-1:b.date>a.date?1:0;
    if(sk==='msg')   return b.msg-a.msg;
    if(sk==='title') return a.title.localeCompare(b.title);
    return 0;
  });
}

function clean(t){return t.replace(/\[image:[^\]]*\]/gi,'').trim();}
function snip(c){
  const txt=clean(c.text);
  if(!q){const t=txt.slice(0,200);return esc(t)+(txt.length>200?'\u2026':'');}
  const ql=q.toLowerCase(),idx=c._tl.indexOf(ql);
  if(idx===-1){return esc(txt.slice(0,200))+(txt.length>200?'\u2026':'');}
  const H=100,s=Math.max(0,idx-H),e=Math.min(txt.length,idx+ql.length+H);
  let out=(s>0?'\u2026':'')+esc(txt.slice(s,e))+(e<txt.length?'\u2026':'');
  out=out.replace(new RegExp(resc(esc(q)),'gi'),m=>'<mark>'+m+'</mark>');
  return out;
}

function renderList(){
  const rows=getSorted(getMatches());
  Nr.hidden=rows.length>0||!q;
  const top=rows.slice(0,200),frag=document.createDocumentFragment();
  top.forEach(c=>{
    const li=document.createElement('li');
    li.className='ci'+(c.file===af?' on':'');
    li.dataset.file=c.file;
    li.innerHTML='<div class="ct">'+esc(c.title)+'</div>'+
                 '<div class="cm">'+c.date+' \u00b7 '+c.msg+' msg</div>'+
                 '<div class="cs">'+snip(c)+'</div>'+
                 '<button class="del" title="Delete">\u00d7</button>';
    const dBtn=li.querySelector('.del');
    let dTimer=null;
    dBtn.addEventListener('click',function(e){
      e.stopPropagation();
      if(this.classList.contains('ask')){
        clearTimeout(dTimer);deleteConv(c,li);
      } else {
        this.classList.add('ask');this.textContent='DEL?';
        dTimer=setTimeout(()=>{this.classList.remove('ask');this.textContent='\u00d7';},2500);
      }
    });
    li.addEventListener('click',()=>openConv(c));
    frag.appendChild(li);
  });
  List.innerHTML='';
  List.appendChild(frag);
  if(rows.length>200){
    const li=document.createElement('li');
    li.style.cssText='padding:9px 12px;font-size:11px;color:#555;border-bottom:1px solid #272727';
    li.textContent='Showing 200 of '+rows.length+' \u2014 refine to see more';
    List.appendChild(li);
  }
}

async function deleteConv(c,li){
  try{
    const r=await fetch(encodeURIComponent(c.file),{method:'DELETE'});
    // 404 = file already gone (e.g. a tab left open across a rebuild/earlier delete).
    // The goal of delete is "make it gone" \u2014 if it already is, that's success: drop the row.
    if(!r.ok && r.status!==404) throw new Error('HTTP '+r.status+(r.status===405?' \u2014 restart with serve.py':''));
    DB=DB.filter(x=>x.file!==c.file);
    if(af===c.file){af=null;Ph.style.display='flex';Dc.style.display='none';Dc.innerHTML='';}
    li.style.cssText='opacity:0;transition:opacity .15s';
    setTimeout(()=>renderList(),160);
  }catch(e){
    const t=document.createElement('div');
    t.style.cssText='position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:#b00;color:#fff;padding:9px 16px;border-radius:7px;font-size:12px;z-index:9999;white-space:nowrap';
    t.textContent='Delete failed: '+String(e);
    document.body.appendChild(t);setTimeout(()=>t.remove(),4000);
  }
}

async function openConv(c){
  af=c.file;
  document.querySelectorAll('.ci').forEach(li=>li.classList.toggle('on',li.dataset.file===af));
  Ph.style.display='none';Dc.hidden=false;Dc.style.display='block';
  Dc.innerHTML='<p style="color:#888;padding:16px 0">Loading\u2026</p>';
  let raw;
  try{
    const r=await fetch(encodeURIComponent(c.file));
    if(!r.ok) throw new Error('HTTP '+r.status);
    raw=await r.text();
  }catch(e){
    Dc.innerHTML='<p style="color:#c00">Could not load '+esc(c.file)+': '+esc(String(e))+'</p>';
    return;
  }
  Dc.innerHTML=renderConv(raw,c,q);
  requestAnimationFrame(()=>{el('detail').scrollTop=0;});
  if(q){const m=Dc.querySelector('mark');if(m)m.scrollIntoView({behavior:'smooth',block:'center'});}
}

function renderConv(raw,c,q){
  const stem=c.file.replace(/\.md$/,'');
  const parts=raw.split(/\r?\n###[ \t]+(USER|ASSISTANT|TOOL)\b[^\r\n]*\r?\n/i);
  let out='<div class="dh"><div class="dt">'+esc(c.title)+'</div>'+
          '<div class="dm">'+c.date+' \u00b7 '+c.msg+' messages</div></div>';
  for(let i=1;i+1<parts.length;i+=2){
    const role=parts[i].trim().toLowerCase();
    const body=parts[i+1].trim();
    if(role==='tool'&&!body.includes('![')) continue;
    out+='<div class="msg '+role+'"><div class="mr">'+role+'</div>'+
         '<div class="mb">'+mdHtml(body,q,stem)+'</div></div>';
  }
  return out;
}

function mdHtml(text,q,stem){
  const blocks=[];
  // Strip [image: file-service://...] upload refs
  text=text.replace(/\[image:[^\]]*\]/gi,'').trim();
  // Render images BEFORE escaping
  text=text.replace(/!\[([^\]]*)\]\(assets\/([^)]+)\)/g,function(_,alt,fn){
    const folder=encodeURIComponent((stem||'')+' assets');
    const file=fn.split('/').map(encodeURIComponent).join('/');
    const idx=blocks.length;
    blocks.push('<img src="'+folder+'/'+file+'" alt="'+esc(alt)+'" loading="lazy" onclick="window.open(this.src)" title="Click to open full size">');
    return 'CODEBLOCK_PLACEHOLDER_'+idx+'_END';
  });
  text=text.replace(/```[\s\S]*?```/g,function(m){
    const inner=m.slice(3,m.lastIndexOf('```'));
    const nl=inner.indexOf('\n');
    const body=nl>=0?inner.slice(nl+1):inner;
    const idx=blocks.length;
    blocks.push('<pre><code>'+esc(body.trim())+'</code></pre>');
    return 'CODEBLOCK_PLACEHOLDER_'+idx+'_END';
  });
  text=esc(text);
  text=text.replace(/`([^`\n]+)`/g,function(_,c){return '<code>'+c+'</code>';});
  text=text.replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>');
  text=text.replace(/\*([^*\n]+)\*/g,'<em>$1</em>');
  if(q) text=text.replace(new RegExp(resc(esc(q)),'gi'),function(m){return '<mark>'+m+'</mark>';});
  text=text.replace(/CODEBLOCK_PLACEHOLDER_(\d+)_END/g,function(_,i){return blocks[+i];});
  return text;
}

function esc(s){
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function resc(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');}

init();
"""

HTML = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ChatGPT Archive</title>
<style>__CSS__</style>
</head>
<body>
<div id="app">
  <div id="sidebar">
    <div id="sh">
      <h1>ChatGPT Archive</h1>
      <p id="stats">Loading\u2026</p>
      <input id="q" type="search" placeholder="Search all messages\u2026" autocomplete="off" spellcheck="false">
      <div id="sb">Sort:
        <button class="s on" data-s="date">Date</button>
        <button class="s" data-s="msg">Messages</button>
        <button class="s" data-s="title">Title</button>
      </div>
      <div id="cats">
        <button class="cat on" id="allcat">All</button>
      </div>
    </div>
    <ul id="list"></ul>
    <p id="nr" hidden>No matches.</p>
  </div>
  <main id="detail">
    <div id="ph">\u2190 Select a conversation</div>
    <div id="dc" hidden></div>
  </main>
</div>
<script>__JS__</script>
</body>
</html>"""

def build_html():
    return HTML.replace("__CSS__", CSS).replace("__JS__", JS)

if __name__ == "__main__":
    main()
