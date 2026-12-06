import csv, json, sys, pathlib, statistics as st
base = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
ref = json.load(open(base/"dati.json", encoding="utf-8"))
# 2026
a26 = {}
for r in csv.reader(open(base/"POSAS_2026_it_Province.csv", encoding="utf-8-sig"), delimiter=";"):
    if len(r) < 6 or not r[2].isdigit(): continue
    a26.setdefault(r[0], {})[int(r[2])] = int(r[5])
# 2016
a16 = {}; on = False; tot = False
for line in open(base/"PopolazioneEta-Territorio-Province.csv", encoding="utf-8-sig"):
    line = line.strip()
    if "Anno:" in line: on = "Anno: 2016" in line and "Tutte le cittadinanze" in line; continue
    if not on: continue
    r = line.split(";")
    if r[0] == "Codice provincia": tot = r[2] == "Totale"; continue
    if not tot: continue
    if len(r) > 100 and r[0].isdigit(): a16[r[0]] = {i: int(v) for i, v in enumerate(r[2:103])}
res = {}; bad = 0
for c, v in ref.items():
    d = {}
    for y, a in (("26", a26[c]), ("16", a16[c])):
        t = sum(a[i] for i in range(101)); o = sum(a[i] for i in range(65, 101)); g = sum(a[i] for i in range(5, 19))
        d["t"+y], d["o"+y], d["y"+y] = t, o, g
        if t != v["t"+y] or round(100*o/t, 2) != v["o"+y] or round(100*g/t, 2) != v["y"+y]: bad += 1; print("DIFF", c, y, t, v["t"+y], round(100*o/t,2), v["o"+y], round(100*g/t,2), v["y"+y])
    res[c] = d
print(len(res), "province, differenze:", bad)
json.dump(res, open(out, "w"))
for k, f in (("o26", lambda d: d["o26"]), ("do", lambda d: d["o26"]-d["o16"]), ("y26", lambda d: d["y26"]), ("dy", lambda d: d["y26"]-d["y16"])):
    x = sorted(f(d) for d in res.values()); n = len(x)
    print(k, "min", x[0], "q20", x[n//5], "q40", x[2*n//5], "q60", x[3*n//5], "q80", x[4*n//5], "max", x[-1], "somma", sum(x), "neg", sum(v < 0 for v in x))
for k in ("t16","t26","o16","o26","y16","y26"): print(k, sum(d[k] for d in res.values()))
