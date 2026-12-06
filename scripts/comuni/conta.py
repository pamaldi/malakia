import csv, json, sys, pathlib, struct, glob
base = pathlib.Path(sys.argv[1])
def cnt(a): return [sum(a[i] for i in range(101)), sum(a[i] for i in range(65,101)), sum(a[i] for i in range(5,19))]
a26 = {}; n26 = {}
for r in csv.reader(open(base/"POSAS_2026_it_Comuni.csv", encoding="utf-8-sig"), delimiter=";"):
    if len(r) < 6 or not r[2].isdigit(): continue
    a26.setdefault(r[0], {})[int(r[2])] = int(r[-1]); n26[r[0]] = r[1]
a16 = {}; n16 = {}
for f in glob.glob(str(base/"PopolazioneEta-Territorio-ComuniProvincia_*.csv")):
    on = tot = False
    for line in open(f, encoding="cp1252"):
        line = line.strip()
        if "Anno:" in line: on = "Anno: 2016" in line and "Tutte le cittadinanze" in line; continue
        if not on: continue
        r = line.split(";")
        if r[0].startswith("Codice"): tot = r[2] == "Totale"; continue
        if tot and len(r) > 100 and r[0].isdigit(): a16[r[0]] = {i: int(v) for i, v in enumerate(r[2:103])}; n16[r[0]] = r[1]
dbf = base/"Limiti01012024_g/Com01012024_g/Com01012024_g_WGS84.dbf"
b = dbf.read_bytes(); nrec, hlen, rlen = struct.unpack("<IHH", b[4:12]); fields=[]; p=32
while b[p] != 0x0D: fields.append((b[p:p+11].split(b"\0")[0].decode(), b[p+16])); p += 32
print(fields)
geo = {}
for i in range(nrec):
    r = b[hlen+i*rlen: hlen+(i+1)*rlen]; o=1; d={}
    for n,l in fields: d[n]=r[o:o+l].decode("utf-8","replace").strip(); o+=l
    geo[d["PRO_COM_T"]] = d
print("2026", len(a26), "2016", len(a16), "confini", len(geo))
s26, s16, sg = set(a26), set(a16), set(geo)
print("tot26", sum(cnt(a)[0] for a in a26.values()), "tot16", sum(cnt(a)[0] for a in a16.values()))
print("26 non in confini", [(c, n26[c]) for c in sorted(s26 - sg)][:60], len(s26 - sg))
print("confini non in 26", [(c, geo[c]["COMUNE"]) for c in sorted(sg - s26)][:60], len(sg - s26))
print("16 non in confini", [(c, n16[c]) for c in sorted(s16 - sg)][:80], len(s16 - sg))
print("confini non in 16", [(c, geo[c]["COMUNE"]) for c in sorted(sg - s16)][:80], len(sg - s16))
json.dump({"a26": {c: cnt(a) for c, a in a26.items()}, "a16": {c: cnt(a) for c, a in a16.items()}, "n26": n26, "n16": n16}, open("conti.json", "w", encoding="utf-8"), ensure_ascii=False)

for c in ("018026","097008","022167","041044","081021","081025"): print(c, geo.get(c,{}).get("COMUNE"), n16.get(c), n26.get(c))
print([ (c,d["COMUNE"]) for c,d in geo.items() if "Albaredo" in d["COMUNE"] or "Campospinoso" in d["COMUNE"]])
