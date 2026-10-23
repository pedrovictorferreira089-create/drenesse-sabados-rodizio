"""Rodízio de 50% aos sábados nas 4 unidades: esteticistas em turmas alternadas, recepção e ASG onde dá."""
import json, pickle, collections, datetime as dt, glob
M = json.load(open("viab_modelo.json")); U = M["unidades"]; P = M["premissas"]
V = json.load(open("viab.json")); S2 = json.load(open("viab_seg2.json"))
F, MARG, TAX, REPOE, PONTAS = P["F"], P["MARG"], P["TAXAS"], P["REPOE"], P["PONTAS"]
UN = ["Petrópolis", "Lagoa Nova", "Capim Macio", "Norte Shopping"]
COD = {1: "Petrópolis", 2: "Lagoa Nova", 3: "Capim Macio", 6: "Norte Shopping"}
# apoio no sábado: hoje -> proposta (quem sai em rodízio). Norte: loja aberta 12 h no shopping, 2 recepcionistas em turnos continuam.
APOIO_NOVO = {"Petrópolis": {"Recepção": 1, "ASG": 1}, "Lagoa Nova": {"Recepção": 1, "ASG": 1},
              "Capim Macio": {"Recepção": 1, "ASG": 1}, "Norte Shopping": {"Recepção": 2, "ASG": 1}}
out = {}
for u in UN:
    o = U[u]; pr = V["produtividade"][u]; R = V["resumo"][u]; sg = S2[u]
    n = o["n_prof"]; dur = pr["dur_media"]; bmin = pr["min_agendados_sab"]
    half = 0.5 * n * 240
    desloc = max(0.0, 1 - half / bmin)
    marc = bmin / dur                       # agendamentos por sábado (inclui faltas)
    at = o["at"]; at_dep = at * (1 - desloc)
    at_seg = {k: v["at"] for k, v in sg.items()}; tot_at = sum(at_seg.values())
    mista_sh = at_seg["mista"] / tot_at
    tk_m = sg["mista"]["fat"] / sg["mista"]["at"]
    # apoio
    ap_hoje = {}; ap_vt = {}; ap_h = {}
    for nome, q, h, sal, vt in o["apoio"]:
        k = "Recepção" if nome.startswith("Recep") else "ASG"
        ap_hoje[k] = ap_hoje.get(k, 0) + q; ap_vt[k] = vt; ap_h[k] = h
    he_ap = o["he"] - o["he_prof"]
    n_ap = sum(ap_hoje.values()); sai = {k: ap_hoje[k] - APOIO_NOVO[u][k] for k in ap_hoje}
    eco_ap = F * sum(sai[k] * ap_vt[k] for k in sai) + F * he_ap * sum(sai.values()) / n_ap
    cen = {}
    for c, tx in TAX.items():
        base = o["cen"][c]
        eco_est = base["eco_C"]
        r = REPOE[c] if PONTAS[u] else 0.0
        # sem critério: modelo do relatório (cliente remarcada de qualquer tipo)
        sem = dict(eco=eco_est, perda=base["perda_C"], repos=base["repos_C"], res=base["C"])
        # com critério: remarca primeiro quem já vem na semana; novas e só-sábado ficam no sábado
        d_at = F * desloc * at                  # atendimentos que vão para a semana por mês
        assert desloc * at <= at * mista_sh + 1e-9, u
        perdidos = d_at * tx["mista"]
        perda = perdidos * tk_m * MARG
        repos = perdidos * r * o["tk_util"] * MARG
        com = dict(eco=eco_est, perda=perda, repos=repos, res=eco_est - perda + repos, perdidos=perdidos)
        cen[c] = dict(sem=sem, com=com, folga=eco_est - perda)   # folga: as 4 h não voltam para a semana (sem reposição)
    # capacidade da semana: vagas livres por semana (máximo observado - média) x 5
    livre_sem = (R["max_util"][0] - R["at_util_media"]) * 5
    out[u] = dict(n=n, n_dep=n / 2, at=at, at_dep=at_dep, marc=marc, marc_dep=marc * (1 - desloc), desloc=desloc,
                  desl_at=desloc * at, desl_marc=desloc * marc, desl_mes=F * desloc * at, fat=o["fat"], fat_desl_mes=F * desloc * o["fat"],
                  mista_sh=mista_sh, mista_sab=at * mista_sh, nova_sh=at_seg["nova"] / tot_at, so_sab_sh=(at_seg["so_sab_com_hist"] + at_seg["so_sab_sem_hist"]) / tot_at,
                  tk_m=tk_m, half_min=half, bmin=bmin, horas_semana=0.5 * n * 4, livre_sem=livre_sem, ocup_sem=o["ocup_sem"],
                  ap_hoje=ap_hoje, ap_novo=APOIO_NOVO[u], ap_h=ap_h, eco_ap=eco_ap, he_ap=he_ap,
                  rec_carga_hoje=at / ap_hoje["Recepção"], rec_carga_dep=at_dep / APOIO_NOVO[u]["Recepção"],
                  asg_carga_hoje=at / ap_hoje["ASG"], asg_carga_dep=at_dep / APOIO_NOVO[u]["ASG"],
                  rec_ph_hoje=at / (ap_hoje["Recepção"] * ap_h["Recepção"]), rec_ph_dep=at_dep / (APOIO_NOVO[u]["Recepção"] * ap_h["Recepção"]),
                  resultado_sab_mes=o["resultado"] * F, cen=cen,
                  eco_vt_he_hoje=F * (o["he_prof"] + o["vt_prof"]))
# ---- agendamentos já marcados nos próximos sábados
t, planos, L, ag = pickle.load(open("auditoria.pkl", "rb")); cods = pickle.load(open("cods_linhas.pkl", "rb"))
prim, util = {}, set()
for i, l in enumerate(L):
    c = cods[i]
    if c is None: continue
    if c not in prim or l["data"] < prim[c]: prim[c] = l["data"]
    if l["data"] >= dt.date(2026, 6, 1) and l["data"].weekday() < 5: util.add(c)
for fn in glob.glob("data26/relatorios_relatorio_atendimentos__*"):
    for a in json.load(open(fn)):
        if a.get("statusAgendamento") == "Atendido":
            d = dt.datetime.strptime(a["dataAgendamento"], "%d/%m/%Y").date()
            if d.weekday() < 5: util.add(a["codigoCliente"])
            prim.setdefault(a["codigoCliente"], d)
FUT = json.load(open("fut_sab.json")); fut = collections.defaultdict(list)
for k, a in FUT.items():
    e, s = k.split("|"); u = COD[int(e)]
    m = [x for x in a if x["statusAgendamento"] == "Marcado"]
    if not m: continue
    mins = sum(x["minutosAgendamento"] for x in m)
    cl = {x["codigoCliente"] for x in m}
    tipo = collections.Counter("semana" if c in util else ("nova" if c not in prim or prim[c] >= dt.date(2026, 8, 1) else "so_sab") for c in cl)
    exc = max(0.0, 1 - out[u]["half_min"] / mins)
    fut[u].append(dict(sab=s, ag=len(m), cli=len(cl), min=mins, prof=len({x["codigoProfissional"] for x in m}), exc=exc,
                       remarcar=round(exc * len(m)), cli_remarcar=round(exc * len(cl)), tipo=dict(tipo)))
for u in UN: out[u]["futuro"] = fut[u]
json.dump(out, open("rodizio.json", "w"), ensure_ascii=False, indent=1)

f = lambda v: f"{v:,.0f}".replace(",", ".")
for u in UN:
    o = out[u]
    print(f"\n== {u}: prof {o['n']:.1f} -> {o['n_dep']:.1f} | at {o['at']:.1f} -> {o['at_dep']:.1f} (desloc {o['desloc']:.0%}, {o['desl_at']:.1f} at/sáb, {o['desl_marc']:.1f} agend/sáb, {f(o['desl_mes'])}/mês, R$ {f(o['fat_desl_mes'])}/mês)")
    print(f"   mista {o['mista_sh']:.0%} ({o['mista_sab']:.1f}/sáb) nova {o['nova_sh']:.0%} só sáb {o['so_sab_sh']:.0%} | horas que vão p/ semana {o['horas_semana']:.1f} h/sem | vagas livres na semana {o['livre_sem']:.0f}/sem, ocup {o['ocup_sem']:.0%}")
    print(f"   apoio {o['ap_hoje']} -> {o['ap_novo']} eco {f(o['eco_ap'])}/mês | recep carga {o['rec_carga_hoje']:.1f} -> {o['rec_carga_dep']:.1f} at ({o['rec_ph_hoje']:.1f}/h -> {o['rec_ph_dep']:.1f}/h) | ASG {o['asg_carga_hoje']:.1f} -> {o['asg_carga_dep']:.1f}")
    for c, r in o["cen"].items():
        print(f"   {c:10} sem critério {f(r['sem']['res']):>6} | com critério {f(r['com']['res']):>6} (eco {f(r['com']['eco'])}, perda {f(r['com']['perda'])}, repos {f(r['com']['repos'])}, perdidos {r['com']['perdidos']:.1f}) | folga {f(r['folga']):>6}")
    for x in o["futuro"]: print("     ", x)
for c in TAX:
    tot = lambda k: sum(out[u]["cen"][c][k]["res"] for u in UN)
    print(c, "sem", f(tot("sem")), "com", f(tot("com")), "folga", f(sum(out[u]["cen"][c]["folga"] for u in UN)), "apoio", f(sum(out[u]["eco_ap"] for u in UN)))
print("desl total/sáb", sum(out[u]["desl_at"] for u in UN), "agend", sum(out[u]["desl_marc"] for u in UN), "R$/mês", sum(out[u]["fat_desl_mes"] for u in UN))
