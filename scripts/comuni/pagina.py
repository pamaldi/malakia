import json, sys, pathlib
G = json.load(open("geo.json", encoding="utf-8")); out = pathlib.Path(sys.argv[1])
tpl = pathlib.Path("modello.html").read_text(encoding="utf-8")
data = "const C=" + json.dumps(G["C"], ensure_ascii=False, separators=(",", ":")) + ";const PB=" + json.dumps(G["pb"]) + ";const VB=" + json.dumps(G["VB"]) + ";"
out.write_text(tpl.replace("/*DATA*/", data), encoding="utf-8"); print(out, out.stat().st_size // 1024, "KB")
