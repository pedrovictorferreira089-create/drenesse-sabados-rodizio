"""Agenda já marcada nos próximos sábados (Belle), por unidade: agendamentos, clientes e quantos passam da metade dos minutos
de hoje (half_min do rodizio.json). Cliente "que já vem na semana" = atendida em dia útil desde 01/06; "nova" = sem atendimento
antes de 01/08 na janela consultada. Grava dados/agenda_sabados.json (só agregados, sem nomes).
Token do Belle na variável BELLE_TOKEN. Uso: python3 agenda_sabados.py <dd/mm/aaaa do 1º sábado> <nº de sábados> [pasta de cache]"""
import collections
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://app.bellesoftware.com.br/api/release/controller/IntegracaoExterna/v1.0/"
S = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(S, "..", "dados")
CACHE = sys.argv[3] if len(sys.argv) > 3 else os.path.join(S, "data")
COD = {1: "Petrópolis", 2: "Lagoa Nova", 3: "Capim Macio", 6: "Norte Shopping"}
HOJE = dt.date.today()


def api(path, **q):
    os.makedirs(CACHE, exist_ok=True)
    fn = os.path.join(CACHE, path.replace("/", "_") + "__" + "_".join(f"{k}-{v}".replace("/", "") for k, v in q.items()) + ".json")
    if os.path.exists(fn):
        return json.load(open(fn))
    req = urllib.request.Request(BASE + path + "?" + urllib.parse.urlencode(q), headers={"Authorization": os.environ.get("BELLE_TOKEN", "")})
    for tentativa in range(4):
        try:
            data = json.loads(urllib.request.urlopen(req, timeout=300).read())
            break
        except Exception:
            if tentativa == 3:
                raise
            time.sleep(20)
    time.sleep(1.7)
    json.dump(data, open(fn, "w"), ensure_ascii=False)
    return data


ini = dt.datetime.strptime(sys.argv[1], "%d/%m/%Y").date()
SABS = [ini + dt.timedelta(weeks=i) for i in range(int(sys.argv[2]))]
RZ = json.load(open(os.path.join(DADOS, "rodizio.json"), encoding="utf-8"))
JANELAS = [(dt.date(2026, 6, 1), dt.date(2026, 6, 30)), (dt.date(2026, 7, 1), dt.date(2026, 9, 30)), (dt.date(2026, 10, 1), HOJE)]
out = {}
for e, u in COD.items():
    util, prim = set(), {}
    for a, b in JANELAS:
        for x in api("relatorios/relatorio_atendimentos", dtInicio=a.strftime("%d/%m/%Y"), dtFim=b.strftime("%d/%m/%Y"), codEstab=str(e)):
            if x["statusAgendamento"] != "Atendido":
                continue
            d = dt.datetime.strptime(x["dataAgendamento"], "%d/%m/%Y").date()
            c = x["codigoCliente"]
            if d.weekday() < 5:
                util.add(c)
            prim[c] = min(prim.get(c, d), d)
    fut = []
    for s in SABS:
        D = s.strftime("%d/%m/%Y")
        m = [x for x in api("relatorios/relatorio_atendimentos", dtInicio=D, dtFim=D, codEstab=str(e)) if x["statusAgendamento"] in ("Marcado", "Confirmado")]
        if not m:
            fut.append(dict(sab=s.isoformat(), ag=0, cli=0, min=0, remarcar=0, tipo={}))
            continue
        mins = sum(x["minutosAgendamento"] for x in m)
        cl = {x["codigoCliente"] for x in m}
        tipo = collections.Counter("semana" if c in util else ("nova" if c not in prim or prim[c] >= dt.date(2026, 8, 1) else "so_sab") for c in cl)
        exc = max(0.0, 1 - RZ[u]["half_min"] / mins)
        fut.append(dict(sab=s.isoformat(), ag=len(m), cli=len(cl), min=mins, prof=len({x["codigoProfissional"] for x in m}), exc=exc,
                        remarcar=round(exc * len(m)), cli_remarcar=round(exc * len(cl)), tipo=dict(tipo)))
    out[u] = fut
json.dump(dict(consulta=HOJE.isoformat(), unidades=out), open(os.path.join(DADOS, "agenda_sabados.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for u, f in out.items():
    print(u, [(x["sab"][5:], x["ag"], x["remarcar"], x["tipo"]) for x in f])
