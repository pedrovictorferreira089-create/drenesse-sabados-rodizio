import sys, collections, datetime as dt, json
sys.path.insert(0, "/home/user/Claude")
import belle_auditoria as au
SAB = sorted(dt.date(2026, 9, 26) - dt.timedelta(weeks=i) for i in range(13))
S = set(SAB)
out = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))  # prof -> data -> status
uni = collections.defaultdict(collections.Counter)
tipos = collections.Counter(); horas = collections.defaultdict(list)
for e, u in au.UNIDS.items():
    for a in au.historico("relatorios/relatorio_atendimentos", "codEstab", e, au.ATE):
        d = au.data_br(a["dataAgendamento"])
        if d not in S: continue
        p = (a["nomeProfissional"] or "").strip() or "(sem profissional)"
        out[p][str(d)][a["statusAgendamento"]] += 1
        uni[p][u] += 1
        tipos[(a["tipoAgendamento"], a["statusAgendamento"])] += 1
        if a["statusAgendamento"] in ("Atendido", "Falhou"):
            h = a["horarioAgendamento"] or ""
            fim = a.get("horaFinalizacao") or ""
            horas[(p, str(d))].append((h, a["minutosAgendamento"] or 0))
print(tipos.most_common(20))
res = {}
for p, dd in out.items():
    trab = {d: dict(c) for d, c in dd.items() if c["Atendido"] + c["Falhou"] > 0}
    res[p] = dict(unidades=dict(uni[p]), dias=trab, so_desmarcado=sorted(d for d, c in dd.items() if not (c["Atendido"] + c["Falhou"])),
                  janela={d: [min(h for h, _ in v), max(h for h, _ in v)] for (pp, d), v in horas.items() if pp == p})
json.dump(res, open("sab_prof.json", "w"), ensure_ascii=False, indent=0)
for p, r in sorted(res.items(), key=lambda x: -len(x[1]["dias"])):
    print(f'{p[:42]:42} sábados={len(r["dias"]):2}  unid={r["unidades"]}  só desmarcado={len(r["so_desmarcado"])}')
