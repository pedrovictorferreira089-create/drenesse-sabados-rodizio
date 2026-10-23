"""Contas pagas com vencimento nos últimos 90 dias (21/06 a 18/09/2026), por unidade e plano de contas."""
import sys, collections, datetime as dt, json
sys.path.insert(0, sys.argv[1])
from ler_cp import ler
ARQ = dict(P=sys.argv[2:4], LN=sys.argv[4:6], CM=sys.argv[6:8], NS=sys.argv[8:9])
INI, FIM = dt.date(2026, 6, 21), dt.date(2026, 9, 18)
D = {u: [x for x in ler(f) if x["Situação"] == "Confirmado" and x["Data do vencimento"] and INI <= x["Data do vencimento"] <= FIM] for u, f in ARQ.items()}
pc = collections.defaultdict(lambda: collections.Counter())
for u, g in D.items():
    for x in g: pc[x["Plano de contas"] or "(vazio)"][u] += x["Valor total"]
print(f"{'Plano de contas (R$ em 90 dias)':46}" + "".join(f"{u:>9}" for u in D))
for k, v in sorted(pc.items(), key=lambda kv: -sum(kv[1].values())):
    print(f"{k[:46]:46}" + "".join(f"{v.get(u, 0):9.0f}" for u in D))
json.dump({u: [{k: (str(v) if isinstance(v, dt.date) else v) for k, v in x.items()} for x in g] for u, g in D.items()}, open("cp90.json", "w"), ensure_ascii=False)
