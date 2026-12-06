"""Compone la pagina con le quattro mappe delle variazioni (province e comuni) dalle due pagine già pubblicate.

Uso: python pagina.py <pagina per provincia> <pagina per comune> <pagina da scrivere>

Dalla pagina per provincia prende i confini delle province, da quella per comune i conteggi
e i confini dei comuni. I valori provinciali sono calcolati nella pagina sommando i comuni.
"""
import json, sys, pathlib

prov, com, out = (pathlib.Path(a) for a in sys.argv[1:4])
dec = json.JSONDecoder()
def const(text, name):
    return dec.raw_decode(text, text.index("const %s=" % name) + len(name) + 7)[0]

tp = prov.read_text(encoding="utf-8"); tc = com.read_text(encoding="utf-8")
P, VBp = const(tp, "P"), const(tp, "VB")
C, PB, VB = const(tc, "C"), const(tc, "PB"), const(tc, "VB")

# controlli: ogni comune ha una provincia disegnata, e i totali sono quelli nazionali
sigle = {p["s"] for p in P}
assert len(P) == len(sigle) == 107 and {c[1] for c in C} == sigle
tot = [sum(c[k] for c in C) for k in range(2, 8)]
print("comuni:", len(C), "province:", len(P))
print("residenti 2016, 2026:", tot[0], tot[1], "| 65 e più:", tot[2], tot[3], "| 5-18:", tot[4], tot[5])
assert tot[:2] == [60163712, 58942828], "i totali non coincidono con quelli nazionali"

# capoluoghi di provincia: il comune con il nome della provincia, salvo le eccezioni;
# dove i capoluoghi sono più d'uno sono indicati tutti. La posizione è il centro del comune.
ECC = {"AO": ["Aosta"], "FC": ["Forlì", "Cesena"], "PU": ["Pesaro", "Urbino"], "MS": ["Massa"],
       "VB": ["Verbania"], "MB": ["Monza"], "BT": ["Barletta", "Andria", "Trani"], "SU": ["Carbonia"]}
BREVE = {"Bolzano/Bozen": "Bolzano", "Reggio di Calabria": "Reggio Calabria", "Reggio nell'Emilia": "Reggio Emilia"}
def centro(d):
    # primo anello del tracciato (il più grande): "M x y l dx dy ... z"
    m, rest = d[1:d.index("z")].split("l"); x, y = map(int, m.split()); v = list(map(int, rest.split()))
    xs, ys = [x], [y]
    for i in range(0, len(v), 2): x += v[i]; y += v[i + 1]; xs.append(x); ys.append(y)
    return (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2
com_di = {}
for c in C: com_di.setdefault(c[1], []).append(c)
CAP = []
for p in P:
    for nome in ECC.get(p["s"], [p["n"]]):
        # un comune riunito con altri ha il nome composto: vale l'inizio del nome
        c = [c for c in com_di[p["s"]] if c[0] == nome] or [c for c in com_di[p["s"]] if c[0].startswith(nome)]
        assert len(c) == 1, (p["s"], nome, [x[0] for x in c])
        CAP.append([BREVE.get(nome, nome), *centro(c[0][8]), c[0][3]])
CAP.sort(key=lambda c: -c[3]); CAP = [c[:3] for c in CAP]
print("capoluoghi:", len(CAP))

js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
data = "const C=%s;const PB=%s;const VB=%s;const PR=%s;const KP=%s;const CAP=%s;" % (
    js(C), js(PB), js(VB), js([[p["n"], p["s"], p["d"]] for p in P]), VB[0] / VBp[0], js(CAP))
tpl = (pathlib.Path(__file__).parent / "modello.html").read_text(encoding="utf-8")
out.write_text(tpl.replace("/*DATA*/", data), encoding="utf-8")
print(out, out.stat().st_size // 1024, "KB")
