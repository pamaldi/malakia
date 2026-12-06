import json, struct, pathlib, sys
base = pathlib.Path(sys.argv[1]); provdir = pathlib.Path(sys.argv[2]); J = json.load(open("unita.json", encoding="utf-8")); U, mg = J["U"], J["mg"]
def dbf(path):
    b = path.read_bytes(); nrec, hlen, rlen = struct.unpack("<IHH", b[4:12]); fields=[]; p=32
    while b[p] != 0x0D: fields.append((b[p:p+11].split(b"\0")[0].decode(), b[p+16])); p += 32
    out=[]
    for i in range(nrec):
        r = b[hlen+i*rlen: hlen+(i+1)*rlen]; o=1; d={}
        for n,l in fields: d[n]=r[o:o+l].decode("utf-8","replace").strip(); o+=l
        out.append(d)
    return out
def shp(path):
    s = path.read_bytes(); p=100; shapes=[]
    while p < len(s):
        _, clen = struct.unpack(">ii", s[p:p+8]); c = s[p+8:p+8+clen*2]; p += 8+clen*2
        nparts, npts = struct.unpack("<ii", c[36:44]); parts = list(struct.unpack("<%di"%nparts, c[44:44+4*nparts])) + [npts]
        pts = struct.unpack("<%dd"%(2*npts), c[44+4*nparts:44+4*nparts+16*npts])
        shapes.append([[(pts[2*k],pts[2*k+1]) for k in range(parts[j],parts[j+1])] for j in range(nparts)])
    return shapes
def area(r): return abs(sum(r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1] for i in range(len(r)-1)))/2
def dp(pts, tol):
    keep=[False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,z=st.pop()
        if z<=a+1: continue
        ax,ay=pts[a]; zx,zy=pts[z]; dx,dy=zx-ax,zy-ay; L=(dx*dx+dy*dy)**.5; m=0; mi=-1
        for i in range(a+1,z):
            d=abs(dx*(pts[i][1]-ay)-dy*(pts[i][0]-ax))/L if L>1e-6 else ((pts[i][0]-ax)**2+(pts[i][1]-ay)**2)**.5
            if d>m: m=d; mi=i
        if m>tol: keep[mi]=True; st+= [(a,mi),(mi,z)]
    return [q for q,k in zip(pts,keep) if k]
cs = shp(base/"Limiti01012024_g/Com01012024_g/Com01012024_g_WGS84.shp"); cd = dbf(base/"Limiti01012024_g/Com01012024_g/Com01012024_g_WGS84.dbf")
ps = shp(provdir/"ProvCM01012024_g_WGS84.shp"); pd = dbf(provdir/"ProvCM01012024_g_WGS84.dbf")
assert len(cs) == len(cd) and len(ps) == len(pd) == 107
sig = {"%03d" % int(d["COD_PROV"]): d["SIGLA"] for d in pd}
xs=[x for sh in ps for r in sh for x,y in r]; ys=[y for sh in ps for r in sh for x,y in r]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); W=10000; sc=W/(x1-x0); H=round((y1-y0)*sc)
def enc(r, tol):
    mid=len(r)//2; q=dp(r[:mid+1],tol)+dp(r[mid:],tol)[1:]
    pts=[]
    for x,y in q:
        t=(round((x-x0)*sc),round((y1-y)*sc))
        if not pts or pts[-1]!=t: pts.append(t)
    if len(pts)>1 and pts[0]==pts[-1]: pts.pop()
    if len(pts)<3: return None
    out="M%d %dl"%pts[0]; out+=" ".join("%d %d"%(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]) for i in range(1,len(pts))); return out+"z"
G={}
for d,sh in zip(cd,cs):
    u=mg.get(d["PRO_COM_T"],d["PRO_COM_T"]); G.setdefault(u,[]).extend(sh)
C=[]; small=0
for u,d in sorted(U.items(), key=lambda t:t[1]["n"]):
    rings=sorted(G[u],key=area,reverse=True); parts=[]
    for i,r in enumerate(rings):
        if i>0 and area(r)<4e5: continue
        e=enc(r,200) or (i==0 and enc(r,0))
        if e: parts.append(e)
    if not parts:
        x,y=rings[0][0]; parts=["M%d %dl6 0 0 6 -6 0z"%(round((x-x0)*sc),round((y1-y)*sc))]; small+=1
    C.append([d["n"],sig[d["p"]],d["v16"][0],d["v26"][0],d["v16"][1],d["v26"][1],d["v16"][2],d["v26"][2],"".join(parts)])
pb="".join(e for sh in ps for r in sh if area(r)>3e6 or len(sh)==1 for e in [enc(r,300)] if e)
json.dump({"C":C,"pb":pb,"VB":[W,H]},open("geo.json","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print(len(C),"unita'", "ridotte a un punto:",small,"KB tracciati:",sum(len(c[8]) for c in C)//1024,"province KB:",len(pb)//1024, W,H)
