"""Base de dados do projeto 'abertura aos sábados': 13 sábados dos últimos 90 dias (04/07 a 26/09/2026) x semana anterior.
Valores pelas regras da auditoria (planos aprovados, parcelas vencidas não pagas descontadas)."""
import collections, datetime as dt, json, os, pickle, sys
sys.path.insert(0, "/home/user/Claude")
import belle_auditoria as au

S = os.path.dirname(os.path.abspath(__file__))
UN = list(au.UNIDS.values())
t, planos, linhas, _ = pickle.load(open(os.path.join(S, "auditoria.pkl"), "rb"))
r2 = lambda x: round(x + 0.0, 2)
SAB = sorted(dt.date(2026, 9, 26) - dt.timedelta(weeks=i) for i in range(13))
DIAS = sorted({s - dt.timedelta(days=k) for s in SAB for k in range(6)})
SET_SAB, SET_DIAS = set(SAB), set(DIAS)

# agenda bruta de todas as unidades (histórico completo, para clientes novos/reativados)
raw = {}
for e, u in au.UNIDS.items():
    raw[u] = au.historico("relatorios/relatorio_atendimentos", "codEstab", e, au.ATE)
hora = lambda a: int((a["horarioAgendamento"] or "00:00")[:2])
turno = lambda h: "manhã" if h < 12 else "tarde" if h < 18 else "noite"

# histórico de atendimentos por cliente (todas as unidades)
hist = collections.defaultdict(list)
for u, ags in raw.items():
    for a in ags:
        if a["statusAgendamento"] == "Atendido":
            hist[a["codigoCliente"]].append(au.data_br(a["dataAgendamento"]))
for v in hist.values():
    v.sort()

def dia(u, d):
    """indicadores de uma unidade (None = todas) num dia"""
    us = [u] if u else UN
    L = [l for l in linhas if l["data"] == d and l["unidade"] in us]
    A = [a for uu in us for a in raw[uu] if au.data_br(a["dataAgendamento"]) == d]
    at = [a for a in A if a["statusAgendamento"] == "Atendido"]
    st = collections.Counter(a["statusAgendamento"] for a in A)
    cli = {(a["codigoCliente"]) for a in at}
    novos = sum(1 for c in cli if hist[c][0] == d)
    reat = sum(1 for c in cli if hist[c][0] < d and max(x for x in hist[c] if x < d) < d - dt.timedelta(days=90))
    hs = [hora(a) for a in at]
    return dict(fat=r2(sum(l["valor"] for l in L)), atend=len(L), cli=len(cli), novos=novos, reativados=reat,
                faltas=st["Falhou"], desmarc=st["Desmarcado"] + st["Cancelado"], agend=len(A),
                minutos=sum(a["minutosAgendamento"] or 0 for a in at), prof=len({a["codigoProfissional"] for a in at}),
                h_ini=min(hs) if hs else None, h_fim=max(hs) if hs else None,
                turnos={k: sum(1 for h in hs if turno(h) == k) for k in ("manhã", "tarde", "noite")})

semanas = []
for s in SAB:
    w = dict(sab=str(s), dias=[str(s - dt.timedelta(days=k)) for k in range(5, 0, -1)], u={})
    for u in UN + [None]:
        w["u"][u or "TOTAL"] = dict(sab=dia(u, s), sem=[dia(u, s - dt.timedelta(days=k)) for k in range(5, 0, -1)])
    semanas.append(w)

# serviços: sábados x dias úteis das mesmas semanas
def servicos(filtro):
    c = collections.defaultdict(lambda: [0, 0.0])
    for l in linhas:
        if filtro(l["data"]):
            for k in (l["unidade"], "TOTAL"):
                c[(k, l["servico"])][0] += 1
                c[(k, l["servico"])][1] += l["valor"]
    return {u: sorted([[s, q, r2(f)] for (uu, s), (q, f) in c.items() if uu == u], key=lambda x: (-x[2], -x[1], x[0])) for u in UN + ["TOTAL"]}
serv_sab = servicos(lambda d: d in SET_SAB)
serv_sem = servicos(lambda d: d in SET_DIAS and d not in SET_SAB)

# horário dos atendimentos de sábado e profissionais
horas = {u: collections.Counter(hora(a) for a in raw[u] if a["statusAgendamento"] == "Atendido" and au.data_br(a["dataAgendamento"]) in SET_SAB) for u in UN}
prof = {u: collections.Counter(l["prof"] for l in linhas if l["data"] in SET_SAB and l["unidade"] == u) for u in UN}
# clientes que, nessas 13 semanas, só vieram aos sábados
janela = collections.defaultdict(set)
for u in UN:
    for a in raw[u]:
        d = au.data_br(a["dataAgendamento"])
        if a["statusAgendamento"] == "Atendido" and SAB[0] - dt.timedelta(days=5) <= d <= SAB[-1]:
            janela[a["codigoCliente"]].add(d.weekday())
cli_sab = {c for c, wd in janela.items() if 5 in wd}
exclusivos = sum(1 for c in cli_sab if janela[c] == {5})

OUT = dict(sabados=[str(s) for s in SAB], unidades=UN, semanas=semanas, servicos_sab=serv_sab, servicos_sem=serv_sem,
           horas_sab={u: dict(sorted(horas[u].items())) for u in UN}, profissionais_sab={u: prof[u].most_common() for u in UN},
           clientes_sab=dict(total=len(cli_sab), so_sabado=exclusivos),
           nota="Valores pelas regras da auditoria; clientes = codigoCliente distintos por dia; novos = 1º atendimento da história no dia; "
                "reativados = sem atendimento nos 90 dias anteriores; dias úteis = seg a sex da semana anterior ao sábado.")
json.dump(OUT, open(os.path.join(S, "sabados_base.json"), "w"), ensure_ascii=False, separators=(",", ":"), default=str)

# ---------- conferência
T = lambda k, u="TOTAL": sum(w["u"][u]["sab"][k] for w in semanas)
print("sábados: fat", r2(T("fat")), "atend", T("atend"), "cli", T("cli"), "faltas", T("faltas"), "desmarc", T("desmarc"), "novos", T("novos"), "reat", T("reativados"))
for u in UN:
    print(" ", u, r2(T("fat", u)), T("atend", u), T("faltas", u), "prof/sáb", round(sum(w["u"][u]["sab"]["prof"] for w in semanas) / 13, 1),
          "horas", min(horas[u]), "-", max(horas[u]), "turnos", {k: sum(w["u"][u]["sab"]["turnos"][k] for w in semanas) for k in ("manhã", "tarde", "noite")})
print("serv sab total", r2(sum(x[2] for x in serv_sab["TOTAL"])), "serv sem total", r2(sum(x[2] for x in serv_sem["TOTAL"])))
print("clientes de sábado", len(cli_sab), "só sábado", exclusivos)
w = semanas[-1]["u"]["TOTAL"]; print("26/09", w["sab"]["fat"], [x["fat"] for x in w["sem"]])
