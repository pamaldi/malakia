import struct, json, sys, pathlib, html
base = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
shp = base/"Limiti01012024_g/ProvCM01012024_g/ProvCM01012024_g_WGS84.shp"
dbf = shp.with_suffix(".dbf")
# --- dbf
b = dbf.read_bytes(); nrec, hlen, rlen = struct.unpack("<IHH", b[4:12]); fields=[]; p=32
while b[p] != 0x0D:
    fields.append((b[p:p+11].split(b"\0")[0].decode(), b[p+16])); p += 32
recs=[]
for i in range(nrec):
    r = b[hlen+i*rlen: hlen+(i+1)*rlen]; o=1; d={}
    for n,l in fields: d[n]=r[o:o+l].decode("utf-8","replace").strip(); o+=l
    recs.append(d)
# --- shp
s = shp.read_bytes(); p=100; shapes=[]
while p < len(s):
    _, clen = struct.unpack(">ii", s[p:p+8]); c = s[p+8:p+8+clen*2]; p += 8+clen*2
    nparts, npts = struct.unpack("<ii", c[36:44])
    parts = list(struct.unpack("<%di"%nparts, c[44:44+4*nparts])) + [npts]
    pts = struct.unpack("<%dd"%(2*npts), c[44+4*nparts:44+4*nparts+16*npts])
    shapes.append([[(pts[2*k],pts[2*k+1]) for k in range(parts[j],parts[j+1])] for j in range(nparts)])
assert len(shapes)==len(recs)==107, (len(shapes),len(recs))
def area(r): return abs(sum(r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1] for i in range(len(r)-1)))/2
def dp(pts, tol):
    keep=[False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,z=st.pop()
        if z<=a+1: continue
        ax,ay=pts[a]; zx,zy=pts[z]; dx,dy=zx-ax,zy-ay; L=(dx*dx+dy*dy)**.5 or 1e-9; m=0; mi=-1
        for i in range(a+1,z):
            d=abs(dx*(pts[i][1]-ay)-dy*(pts[i][0]-ax))/L if L>1e-6 else ((pts[i][0]-ax)**2+(pts[i][1]-ay)**2)**.5
            if d>m: m=d; mi=i
        if m>tol: keep[mi]=True; st+= [(a,mi),(mi,z)]
    return [q for q,k in zip(pts,keep) if k]
xs=[x for sh in shapes for r in sh for x,y in r]; ys=[y for sh in shapes for r in sh for x,y in r]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); W=560; sc=W/(x1-x0); H=round((y1-y0)*sc)
data=json.load(open(base/"dati.json",encoding="utf-8"))
provs=[]
for rec,sh in zip(recs,shapes):
    code="%03d"%int(rec["COD_PROV"]); d=[]
    for r in sh:
        if area(r)<3e6 and len(sh)>1: continue
        mid=len(r)//2
        q=dp(r[:mid+1],350)+dp(r[mid:],350)[1:]
        if len(q)<4: continue
        d.append("M"+" ".join("%.1f,%.1f"%((x-x0)*sc,(y1-y)*sc) for x,y in q)+"Z")
    v=data[code]
    provs.append(dict(c=code,n=v["n"],s=rec.get("SIGLA",""),d="".join(d),t26=v["t26"],t16=v["t16"],o26=v["o26"],o16=v["o16"],y26=v["y26"],y16=v["y16"]))
T16=sum(p["t16"] for p in provs); T26=sum(p["t26"] for p in provs)
it={k:round(sum(p[k]*p["t"+k[1:]] for p in provs)/(T26 if k.endswith("26") else T16),1) for k in ("o16","o26","y16","y26")}
tpl=(pathlib.Path(__file__).parent/"template.html").read_text(encoding="utf-8")
page=tpl.replace("/*DATA*/", "const P="+json.dumps(provs,ensure_ascii=False,separators=(",",":"))+";const IT="+json.dumps(it)+";const VB=[%d,%d];"%(W,H))
out.write_text(page,encoding="utf-8"); print(out, len(page)//1024,"KB", W,H, it, sum(len(p["d"]) for p in provs)//1024)
