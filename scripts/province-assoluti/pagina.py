import json, re, sys, pathlib
src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"); ass = json.load(open(sys.argv[2])); out = pathlib.Path(sys.argv[3])
m = re.search(r"const P=(\[.*?\]);const IT=.*?;const VB=(\[\d+,\d+\]);", src, re.S)
P = json.loads(m.group(1))
for p in P:
    p.update(ass[p["c"]])
    if "Ã" in p["n"]: p["n"] = p["n"].encode("cp1252").decode("utf-8")
IT = {k: sum(p[k] for p in P) for k in ("t16", "t26", "o16", "o26", "y16", "y26")}
head = src[:src.index("<h1>")]; assert "</style></head><body><main>" in head
head = head.replace("<title>Italia: anziani e ragazzi per provincia, 2016–2026</title>", "<title>Italia: anziani e ragazzi per provincia in numeri assoluti, 2016–2026</title>")
body = '''<h1>Italia: anziani e ragazzi per provincia, numeri assoluti</h1>
<p class="lead">Quante persone con 65 anni e più in più, e quanti residenti fra 5 e 18 anni in meno, fra il 1° gennaio 2016 e il 1° gennaio 2026. Nelle mappe il cerchio dà il numero di persone, il colore la variazione in percentuale sul 2016. Passare il puntatore su una provincia per i valori. Le quote sulla popolazione sono in <a href="italia-anziani-e-ragazzi-per-provincia.html">Italia: anziani e ragazzi per provincia</a>.</p>
<div class="grid" id="grid"></div>
<section class="card" style="margin-top:18px"><h2>Le due variazioni a confronto, provincia per provincia</h2>
<p class="sub" style="min-height:0">A sinistra i residenti fra 5 e 18 anni, a destra quelli con 65 anni e più. Le due metà hanno la stessa scala.</p>
<div class="ctl"><span>Misura</span><button data-m="a">Persone</button><button data-m="p">% sul 2016</button><span style="margin-left:14px">Ordina per</span><button data-s="do">65 e più</button><button data-s="dy">5–18 anni</button><button data-s="n">Nome</button></div>
<div class="legend" style="margin:0 0 6px"><span><i style="background:#dc3c3d"></i>5–18 anni</span><span><i style="background:#257de0"></i>65 anni e più</span></div>
<div id="bars"></div></section>
<details><summary>Tabella dei dati (107 province)</summary><table class="t" id="tab"></table></details>
<p class="note"><b>Fonte.</b> Istat, demo.istat.it: «Popolazione residente per età e sesso al 1° gennaio 2026 (stima)», per provincia; «Ricostruzione della popolazione intercensuaria», popolazione al 1° gennaio 2016 per età e provincia. Confini: Istat, confini delle unità amministrative al 1° gennaio 2024, versione generalizzata. Dati scaricati il 5 dicembre 2026, elaborati il 6 dicembre 2026.<br>
<b>Note.</b> Il dato 2026 è una stima provvisoria. Le classi sono 65 anni e più e 5–18 anni compiuti, estremi inclusi. La variazione in persone è la differenza fra i due conteggi; quella percentuale è la stessa differenza divisa per il conteggio del 2016. L'area del cerchio è proporzionale al numero di persone, con la stessa scala nelle due mappe; il cerchio tratteggiato segnala una variazione di segno opposto alle altre. I numeri assoluti dipendono anzitutto dalla dimensione della provincia, per questo il colore usa la percentuale. La Sardegna è rappresentata con le cinque province in vigore fino al 2025, come nei dati.</p>
</main><div id="tip"></div>
<script>
'''
js = r'''
const BLUE=["#cce3fd","#84b9f3","#338ced","#1757ac","#0e3d7e"], RED=["#fde0dd","#f5a9a4","#ec6a68","#c32f33","#7f1518"], CB="#257de0", CR="#dc3c3d";
const n0=x=>String(Math.round(x)).replace(/\B(?=(\d{3})+$)/g,"."), sg=x=>(x>0?"+":x<0?"−":"")+n0(Math.abs(x));
const f1=x=>Math.abs(x).toFixed(1).replace(".",","), sp=x=>(x>0?"+":x<0?"−":"")+f1(x)+"%";
P.forEach(p=>{p.do=p.o26-p.o16;p.dy=p.y26-p.y16;p.po=100*p.do/p.o16;p.py=100*p.dy/p.y16;
 let best=null,ba=0;p.d.split("Z").filter(Boolean).forEach(s=>{const q=s.slice(1).trim().split(" ").map(t=>t.split(",").map(Number));let a=0,cx=0,cy=0;
  for(let i=0;i<q.length;i++){const [x0,y0]=q[i],[x1,y1]=q[(i+1)%q.length],f=x0*y1-x1*y0;a+=f;cx+=(x0+x1)*f;cy+=(y0+y1)*f}
  if(Math.abs(a)>ba){ba=Math.abs(a);best=[cx/(3*a),cy/(3*a)]}});p.xy=best});
const ITp={po:100*(IT.o26-IT.o16)/IT.o16,py:100*(IT.y26-IT.y16)/IT.y16};
const giu=P.filter(p=>p.do<0).map(p=>p.n).join(", "), su=P.filter(p=>p.dy>0).map(p=>p.n).join(", ");
const AMAX=Math.max(...P.map(p=>Math.max(Math.abs(p.do),Math.abs(p.dy)))), RMAX=24, rad=v=>RMAX*Math.sqrt(Math.abs(v)/AMAX);
const M=[
 {k:"po",a:"do",t:"65 anni e più: quanti in più, 2016–2026",s:`Italia: da ${n0(IT.o16)} a ${n0(IT.o26)}, ${sg(IT.o26-IT.o16)} persone (${sp(ITp.po)}). ${giu?"Calano solo a "+giu+".":""}`,col:BLUE,br:[6,9,12,15],lab:["meno di +6%","+6 – +9%","+9 – +12%","+12 – +15%","+15% e oltre"]},
 {k:"py",a:"dy",t:"5–18 anni: quanti in meno, 2016–2026",s:`Italia: da ${n0(IT.y16)} a ${n0(IT.y26)}, ${sg(IT.y26-IT.y16)} persone (${sp(ITp.py)}). ${su?"Crescono solo a "+su+".":""}`,col:RED,neg:true,br:[4,7,10,13],lab:["calo sotto 4% (o aumento)","−4 – −7%","−7 – −10%","−10 – −13%","−13% e oltre"]}];
const tip=document.getElementById("tip"), grid=document.getElementById("grid"), NS="http://www.w3.org/2000/svg";
const el=(t,a,par)=>{const n=document.createElementNS(NS,t);for(const k in a)n.setAttribute(k,a[k]);if(par)par.appendChild(n);return n};
function cls(m,v){const x=m.neg?-v:v;let i=0;while(i<m.br.length&&x>=m.br[i])i++;return i}
function show(e,p){tip.innerHTML=`<b>${p.n}</b><table><tr><td></td><td>2016</td><td>2026</td><td>var.</td><td>var. %</td></tr><tr><td>65 e più</td><td>${n0(p.o16)}</td><td>${n0(p.o26)}</td><td>${sg(p.do)}</td><td>${sp(p.po)}</td></tr><tr><td>5–18 anni</td><td>${n0(p.y16)}</td><td>${n0(p.y26)}</td><td>${sg(p.dy)}</td><td>${sp(p.py)}</td></tr><tr><td>Residenti</td><td>${n0(p.t16)}</td><td>${n0(p.t26)}</td><td>${sg(p.t26-p.t16)}</td><td>${sp(100*(p.t26-p.t16)/p.t16)}</td></tr></table>`;
 tip.style.opacity=1;const w=tip.offsetWidth,h=tip.offsetHeight;let x=e.clientX+14,y=e.clientY+14;if(x+w>innerWidth-8)x=e.clientX-w-14;if(y+h>innerHeight-8)y=e.clientY-h-14;tip.style.left=x+"px";tip.style.top=y+"px"}
const hide=()=>{tip.style.opacity=0};
function hl(c,on){document.querySelectorAll('[data-c="'+c+'"]').forEach(n=>n.classList.toggle("hl",on))}
M.forEach(m=>{const card=document.createElement("section");card.className="card";
 const s=[...P].sort((a,b)=>a[m.a]-b[m.a]),lo=s[0],hi=s[s.length-1];
 card.innerHTML=`<h2>${m.t}</h2><p class="sub">${m.s}</p>`;
 const svg=el("svg",{viewBox:`0 0 ${VB[0]} ${VB[1]}`,role:"img","aria-label":m.t+", mappa per provincia"});
 P.forEach(p=>{const n=el("path",{d:p.d,class:"p","data-c":p.c,fill:m.col[cls(m,p[m.k])]},svg);
  n.addEventListener("mousemove",e=>show(e,p));n.addEventListener("mouseenter",()=>hl(p.c,true));n.addEventListener("mouseleave",()=>{hl(p.c,false);hide()})});
 [...P].sort((a,b)=>Math.abs(b[m.a])-Math.abs(a[m.a])).forEach(p=>{const odd=m.neg?p[m.a]>0:p[m.a]<0;
  el("circle",{cx:p.xy[0],cy:p.xy[1],r:Math.max(rad(p[m.a]),1.2),class:"b"+(odd?" odd":"")},svg)});
 card.appendChild(svg);
 const cnt=m.col.map((_,i)=>P.filter(p=>cls(m,p[m.k])==i).length);
 const lg=document.createElement("div");lg.className="legend";lg.innerHTML=m.col.map((c,i)=>`<span><i style="background:${c}"></i>${m.lab[i]} <span style="color:var(--text2)">(${cnt[i]})</span></span>`).join("");card.appendChild(lg);
 const sz=document.createElement("div");sz.className="legend";sz.innerHTML=`<span style="color:var(--text2)">Cerchio = persone:</span>`+[10000,50000,100000].map(v=>{const r=rad(v),d=2*r+3;return `<span><svg style="width:${d}px;height:${d}px" viewBox="0 0 ${d} ${d}"><circle class="b" cx="${d/2}" cy="${d/2}" r="${r}"/></svg>${n0(v)}</span>`}).join("");card.appendChild(sz);
 const ex=document.createElement("p");ex.className="ext";ex.textContent=m.neg?`Calo più forte: ${lo.n} ${sg(lo[m.a])} (${sp(lo[m.k])}). All'estremo opposto: ${hi.n} ${sg(hi[m.a])} (${sp(hi[m.k])}).`:`Aumento più forte: ${hi.n} ${sg(hi[m.a])} (${sp(hi[m.k])}). All'estremo opposto: ${lo.n} ${sg(lo[m.a])} (${sp(lo[m.k])}).`;card.appendChild(ex);grid.appendChild(card)});
// barre contrapposte
let bm="a",bs="do";const bars=document.getElementById("bars");
function nice(x){const e=Math.pow(10,Math.floor(Math.log10(x))),f=x/e;return (f<1.5?1:f<3.5?2:f<7.5?5:10)*e}
function drawBars(){const ky=bm=="a"?"dy":"py",ko=bm=="a"?"do":"po",fmt=bm=="a"?n0:(v=>n0(v)+"%");
 const sk=bs=="n"?null:(bs=="do"?ko:ky);
 const r=[...P].sort((a,b)=>sk?(bs=="dy"?a[sk]-b[sk]:b[sk]-a[sk]):a.n.localeCompare(b.n));
 const W=1100,RH=15,TOP=26,ZL=466,ZR=634,LEN=400,H=TOP+RH*r.length+6;
 const mx=Math.max(...P.map(p=>Math.max(Math.abs(p[ky]),Math.abs(p[ko])))),sc=LEN/mx,step=nice(mx/4);
 bars.innerHTML="";const svg=el("svg",{viewBox:`0 0 ${W} ${H}`,role:"img","aria-label":"Variazione 2016–2026 per provincia: 5–18 anni a sinistra, 65 anni e più a destra"},bars);
 for(let v=0;v<=mx;v+=step){[[ZL-v*sc,v?"−"+fmt(v):"0"],[ZR+v*sc,v?"+"+fmt(v):"0"]].forEach(([x,t])=>{el("line",{x1:x,x2:x,y1:TOP-4,y2:H-4,class:v?"gl":"ax"},svg);el("text",{x:x,y:TOP-9,class:"tk","text-anchor":"middle"},svg).textContent=t})}
 r.forEach((p,i)=>{const y=TOP+i*RH,g=el("g",{class:"row","data-c":p.c},svg);
  el("rect",{x:0,y:y,width:W,height:RH,class:"hit"},g);
  const wy=Math.max(Math.abs(p[ky])*sc,1),wo=Math.max(Math.abs(p[ko])*sc,1);
  el("rect",{x:p[ky]<0?ZL-wy:ZL,y:y+3,width:wy,height:9,rx:2,fill:CR},g);
  el("rect",{x:p[ko]<0?ZR-wo:ZR,y:y+3,width:wo,height:9,rx:2,fill:CB},g);
  el("text",{x:(ZL+ZR)/2,y:y+11.5,class:"nm","text-anchor":"middle"},g).textContent=p.n;
  g.addEventListener("mousemove",e=>show(e,p));g.addEventListener("mouseenter",()=>hl(p.c,true));g.addEventListener("mouseleave",()=>{hl(p.c,false);hide()})});
 document.querySelectorAll(".ctl button").forEach(b=>b.classList.toggle("on",b.dataset.m==bm||b.dataset.s==bs))}
document.querySelector(".ctl").addEventListener("click",e=>{const d=e.target.dataset;if(d.m)bm=d.m;else if(d.s)bs=d.s;else return;drawBars()});drawBars();
// tabella
const cols=[["n","Provincia"],["t26","Residenti 2026"],["o16","65+ 2016"],["o26","65+ 2026"],["do","var. 65+"],["po","var. % 65+"],["y16","5–18 2016"],["y26","5–18 2026"],["dy","var. 5–18"],["py","var. % 5–18"]];let sk="do",sd=-1;
const cell=(k,v)=>k=="n"?v:k=="do"||k=="dy"?sg(v):k=="po"||k=="py"?sp(v):n0(v);
function tab(){const r=[...P].sort((a,b)=>sk=="n"?sd*a.n.localeCompare(b.n):sd*(a[sk]-b[sk]));const it={n:"Italia",...IT,do:IT.o26-IT.o16,dy:IT.y26-IT.y16,...ITp};
 document.getElementById("tab").innerHTML="<tr>"+cols.map(c=>`<th data-k="${c[0]}">${c[1]}${c[0]==sk?(sd>0?" ▲":" ▼"):""}</th>`).join("")+"</tr>"+r.map(p=>"<tr>"+cols.map(c=>`<td>${cell(c[0],p[c[0]])}</td>`).join("")+"</tr>").join("")+"<tr>"+cols.map(c=>`<td><b>${cell(c[0],it[c[0]])}</b></td>`).join("")+"</tr>"}
document.getElementById("tab").addEventListener("click",e=>{const k=e.target.dataset.k;if(!k)return;if(k==sk)sd=-sd;else{sk=k;sd=k=="n"?1:-1}tab()});tab();
</script></body></html>
'''
css = '''circle.b{fill:rgba(255,255,255,.35);stroke:#191919;stroke-width:1.1;pointer-events:none;filter:drop-shadow(0 0 .9px #fff)}circle.b.odd{stroke-dasharray:2 2}
.legend svg{display:inline-block;width:auto;overflow:visible}
.ctl{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:13px;color:var(--text2);margin:0 0 10px}
.ctl button{font:inherit;color:var(--text);background:var(--surface);border:1px solid #c2c2c2;border-radius:6px;padding:3px 10px;cursor:pointer}
.ctl button.on{background:#191919;color:#fff;border-color:#191919}
#bars text{font-size:11px;fill:var(--text)}#bars text.tk{fill:var(--text2);font-variant-numeric:tabular-nums}
#bars .gl{stroke:#e7e7e7}#bars .ax{stroke:#c2c2c2}#bars .hit{fill:transparent}#bars .row.hl .hit{fill:#f0f0ee}#bars .row{cursor:default}
#tip{max-width:340px!important}
'''
head = head.replace("</style>", css + "</style>")
data = "const P=" + json.dumps(P, ensure_ascii=False, separators=(",", ":")) + ";const IT=" + json.dumps(IT) + ";const VB=" + m.group(2) + ";"
out.write_text(head + body + data + js, encoding="utf-8")
print(out, IT)
for k, f in (("do<0", lambda p: p["o26"] < p["o16"]), ("dy>0", lambda p: p["y26"] > p["y16"])): print(k, [p["n"] for p in P if f(p)])
