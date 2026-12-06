import json, struct, pathlib, sys
base = pathlib.Path(sys.argv[1]); J = json.load(open("conti.json", encoding="utf-8"))
a26, a16, n26 = J["a26"], J["a16"], J["n26"]
b = (base/"Limiti01012024_g/Com01012024_g/Com01012024_g_WGS84.dbf").read_bytes(); nrec, hlen, rlen = struct.unpack("<IHH", b[4:12]); fields=[]; p=32
while b[p] != 0x0D: fields.append((b[p:p+11].split(b"\0")[0].decode(), b[p+16])); p += 32
geo = []
for i in range(nrec):
    r = b[hlen+i*rlen: hlen+(i+1)*rlen]; o=1; d={}
    for n,l in fields: d[n]=r[o:o+l].decode("utf-8","replace").strip(); o+=l
    geo.append(d)
gn = {d["PRO_COM_T"]: d["COMUNE"] for d in geo}
for c, n in (("097008","Bellano"),("022167","San Michele all'Adige"),("041044","Pesaro"),("018026","Campospinoso Albaredo")): assert gn[c] == n, (c, gn[c])
# codice dei dati -> codice dell'unita' (confini 2024, con le fusioni necessarie)
m26 = {"024128": "024103", "025075": "025002", "028108": "028022", "081025": "081021"}
m16 = {"005079":"005122","005110":"005122","012009":"012144","012018":"012144","012095":"012144","013199":"013256","013228":"013256","018002":"018026",
       "022027":"022253","022030":"022253","022063":"022253","022152":"022253","022154":"022253","022046":"022252","022088":"022252","022111":"022252",
       "022041":"022254","022070":"022254","022211":"022254","022080":"022167","041032":"041044","041033":"099030","041060":"099031","097085":"097008"}
for c, n in (("001063","Caselle Torinese"),("001028","Borgaro Torinese"),("001265","Settimo Torinese"),("001130","Leini"),("001316","Mappano")): assert gn[c] == n, (c, gn[c])
mg = {"001063":"001316","001028":"001316","001265":"001316","001130":"001316","024044": "024103", "025070": "025002", "028098": "028022", "081025": "081021"}   # confini da unire
names = {"001316": "Mappano con Borgaro Torinese, Caselle Torinese, Leini e Settimo Torinese", "024103": "Sovizzo (con Gambugliano)", "025002": "Setteville (Alano di Piave e Quero Vas)", "028022": "Santa Caterina d'Este (Carceri e Vighizzolo d'Este)", "081021": "Trapani e Misiliscemi"}
U = {}
for d in geo:
    u = mg.get(d["PRO_COM_T"], d["PRO_COM_T"]); U.setdefault(u, {"n": names.get(u) or gn[u], "p": "%03d" % int(d["COD_PROV"]) if u == d["PRO_COM_T"] else None, "v16": [0,0,0], "v26": [0,0,0]})
for u, d in U.items():
    if d["p"] is None: d["p"] = u[:3]
for src, mp, k in ((a26, m26, "v26"), (a16, m16, "v16")):
    for c, v in src.items():
        u = mp.get(c, c); u = mg.get(u, u); assert u in U, (k, c)
        U[u][k] = [x + y for x, y in zip(U[u][k], v)]
print(len(U), "unita'", [sum(d[k][i] for d in U.values()) for k in ("v16", "v26") for i in range(3)])
print("vuoti", [(u, d["n"], d["v16"], d["v26"]) for u, d in U.items() if not (d["v16"][0] and d["v26"][0])])
json.dump({"U": U, "mg": mg}, open("unita.json", "w", encoding="utf-8"), ensure_ascii=False)
def q(x, ps=(0, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, 1)): x = sorted(x); return [round(x[min(int(p*len(x)), len(x)-1)], 1) for p in ps]
for i, lab in ((1, "65+"), (2, "5-18")):
    v = [d for d in U.values()]
    print(lab, "n16<20:", sum(d["v16"][i] < 20 for d in v), "<30:", sum(d["v16"][i] < 30 for d in v), "<50:", sum(d["v16"][i] < 50 for d in v), "<100:", sum(d["v16"][i] < 100 for d in v))
    pc = [100*(d["v26"][i]-d["v16"][i])/d["v16"][i] for d in v if d["v16"][i] >= 30]
    print("  % quantili", q(pc), "segno opposto:", sum((x < 0) if i == 1 else (x > 0) for x in pc), "su", len(pc))
    # pesato per popolazione
