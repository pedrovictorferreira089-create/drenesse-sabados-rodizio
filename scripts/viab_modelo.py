"""Modelo de viabilidade dos sábados: custo do sábado por unidade e as três situações (manter, fechar, rodízio)."""
import json, collections
from cadastro import carregar, pessoa

UN = ["Petrópolis", "Lagoa Nova", "Capim Macio", "Norte Shopping"]
F = 52 / 12                      # sábados por mês
ENC = 0.29                       # encargos e provisões sobre salário (FGTS, 13º, férias + 1/3, FGTS sobre provisões)
DSR = 0.17                       # reflexo da hora extra no descanso semanal remunerado
VAR = dict(comissao=0.07, insumos=0.10, impostos_taxas=0.12)   # comissão: média ponderada das vendas do sábado pela política de metas
MARG = 1 - sum(VAR.values())     # margem de contribuição
# consumo do sábado medido nas contas pagas dos últimos 90 dias (cp/sabado_4un.py): energia e água pelas horas abertas,
# lavanderia pelos atendimentos e frutas da equipe pelas horas trabalhadas. O Norte Shopping não tem conta de energia nem de água
# (vêm nos encargos do shopping): usa o custo médio por hora das unidades de rua.
CP = json.load(open("cp_sabado_4un.json"))
H_ABERTA = {"Petrópolis": 5, "Lagoa Nova": 5, "Capim Macio": 5, "Norte Shopping": 12}
_ruas = ("Petrópolis", "Lagoa Nova", "Capim Macio")
EA_HORA = sum(CP[u]["base"]["energia_mes"] + CP[u]["base"]["agua_mes"] for u in _ruas) / sum(CP[u]["base"]["horas_mes"] for u in _ruas)
OP_EA = {u: ((CP[u]["itens"]["energia"] or 0) + (CP[u]["itens"]["agua"] or 0)) if u in _ruas else EA_HORA * H_ABERTA[u] for u in CP}
OP_LF = {u: CP[u]["itens"]["lavanderia"] + CP[u]["itens"]["frutas"] for u in CP}
TRANSF = dict(otimista=0.7, central=0.5, pessimista=0.3)
# clientes novas que compraram plano num sábado: a perda depende de como elas frequentam depois da compra (captacao_dados.py)
# quem já veio em dia útil perde como a cliente que também vem na semana; quem só veio no sábado, como a que só vem no sábado;
# quem ainda não voltou fica com a taxa geral de captação.
CAPT = json.load(open("captacao.json"))
def cap_ef(u, sc):
    g, tx = CAPT[u], TAXAS[sc]
    pesos = {"util": tx["mista"], "so_sab": tx["so_sab_sem_hist"], "sem_sessao": tx["captacao"]}
    tot = sum(g.get(k, {}).get("valor", 0) for k in pesos)
    return sum(g.get(k, {}).get("valor", 0) * r for k, r in pesos.items()) / tot if tot else tx["captacao"]  # das clientes que se perderiam, quantas aceitam ir à unidade que fica aberta
HORAS_UTIL_ESTAGIO = 29 * F      # estágio: 29 h por semana
TAXAS = {  # parte que NÃO migra para dia útil se o sábado fechar
    "otimista":   dict(mista=0.05, so_sab_com_hist=0.30, so_sab_sem_hist=0.60, captacao=0.30),
    "central":    dict(mista=0.15, so_sab_com_hist=0.50, so_sab_sem_hist=0.80, captacao=0.50),
    "pessimista": dict(mista=0.30, so_sab_com_hist=0.70, so_sab_sem_hist=1.00, captacao=0.80)}
# apoio no sábado (folha de ponto de julho; Lagoa Nova sem recepção no arquivo de ponto -> estimada)
APOIO = {
    "Petrópolis": [("Recepção", 2, 4.1, 1700, 11.2), ("ASG", 1, 4.1, 1621, 12.0)],
    "Lagoa Nova": [("Recepção (estimada)", 2, 4.0, 1700, 10.4), ("ASG", 2, 4.15, 1621, 11.2)],
    "Capim Macio": [("Recepção", 1, 4.3, 1700, 10.4), ("ASG", 1, 4.9, 1621, 10.4)],
    "Norte Shopping": [("Recepção", 2, 7.6, 1700, 11.2), ("ASG", 1, 3.9, 1621, 10.4)]}
ESCRITORIO = {"Emilly da Silva Rodrigues"}  # hoje no escritório (parcerias)
# horários liberados nas pontas do dia útil que são preenchidos por clientes que hoje não acham esteticista
REPOE = dict(otimista=1.0, central=0.8, pessimista=0.5)
PONTAS = {"Petrópolis": True, "Lagoa Nova": True, "Capim Macio": True, "Norte Shopping": False}  # Norte: a semana já tem horário sobrando

V = json.load(open("viab.json")); X = json.load(open("viab_extra.json")); S2 = json.load(open("viab_seg2.json"))
B = json.load(open("sab_prof.json")); E = json.load(open("equipe_sabado.json"))
cad, vt, fol = carregar()
ch = lambda sal, est: sal * 1.0833 / HORAS_UTIL_ESTAGIO if est else sal * (1 + ENC) / 220

# ---- custo-hora médio e VT médio das profissionais de cada unidade (ponderado pelos sábados trabalhados; só quem está na folha)
prof = {u: dict(peso=0, ch=0.0, vt=0.0, nomes=[]) for u in UN}
for b, x in B.items():
    if not x["dias"] or b in ESCRITORIO: continue
    u = max(x["unidades"], key=x["unidades"].get)
    p = pessoa(b, cad, vt, fol)
    if not p["folha"] or not p["salario"]: continue
    est = p["cargo"] == "ESTAGIO"
    w = len(x["dias"])
    prof[u]["peso"] += w; prof[u]["ch"] += w * ch(p["salario"], est); prof[u]["vt"] += w * (p["vt_dia"] or (5.2 if est else 10.4))
    prof[u]["nomes"].append((b, p["cargo"], p["salario"], w))
# ---- hora extra de sábado (julho) por unidade, só CLT e só quem é da unidade
he = collections.defaultdict(float)
SJ = ["2026-07-04", "2026-07-11", "2026-07-18", "2026-07-25"]
for p in E["pessoas"]:
    if p["unidade"] not in UN or p["estagio"]: continue
    if not (pessoa(p["nome"], cad, vt, fol)["folha"]): continue
    sal = p["salario"] or 1768
    m = sum(p["sab"].get(d, {}).get("he1", 0) for d in SJ) / 60
    he[(p["unidade"], "prof" if p["belle"] else "apoio")] += m * sal / 220 * 1.5
out = {}
for u in UN:
    R = V["resumo"][u]; P = V["produtividade"][u]
    n_prof = P["sab"]["prof_dia"]
    chp = prof[u]["ch"] / prof[u]["peso"]; vtp = prof[u]["vt"] / prof[u]["peso"]
    pessoal_prof = n_prof * 4 * chp
    pessoal_apoio = sum(n * h * ch(sal, False) for _, n, h, sal, _ in APOIO[u])
    vt_prof = n_prof * vtp; vt_apoio = sum(n * v for _, n, _, _, v in APOIO[u])
    he_prof = he[(u, "prof")] / 4 * (1 + ENC) * (1 + DSR); he_apoio = he[(u, "apoio")] / 4 * (1 + ENC) * (1 + DSR)
    op_ea, op_lf = OP_EA[u], OP_LF[u]; op = op_ea + op_lf
    fat = R["fat_sab_media"]; at = R["at_sab_media"]; ticket = fat / at
    margem = fat * MARG
    custo = pessoal_prof + pessoal_apoio + he_prof + he_apoio + vt_prof + vt_apoio + op
    pe = custo / (ticket * MARG)
    # ---- situação B: fechar e redistribuir as 4 h na semana
    eco_B = F * (he_prof + he_apoio + vt_prof + vt_apoio + op_ea)   # lavanderia segue os atendimentos e frutas seguem as horas da equipe: não somem
    seg = S2[u]; vend_novas = X[u]["sab_nova"]["valor"]
    tk_util = R["fat_util_media"] / R["at_util_media"]
    cen = {}
    for nome, tx in TAXAS.items():
        perda_ses = F / 13 * sum(seg[k]["fat"] * tx[k] for k in ("mista", "so_sab_com_hist", "so_sab_sem_hist")) * MARG
        tx_cap = cap_ef(u, nome)
        perda_cap = F / 13 * vend_novas * tx_cap * MARG
        # ---- situação C: rodízio, metade das profissionais por sábado (recepção, ASG e unidade aberta continuam)
        desloc = max(0.0, 1 - 0.5 * n_prof * 240 / P["min_agendados_sab"])
        eco_C = F * 0.5 * (he_prof + vt_prof)
        perda_C = desloc * perda_ses
        # ---- reposição: os horários que as clientes perdidas deixam livres vão para clientes das pontas (ticket do dia útil)
        at_ant = F / 13 * sum(seg[k]["at"] * tx[k] for k in ("mista", "so_sab_com_hist", "so_sab_sem_hist"))
        at_nov = F / 13 * seg["nova"]["at"] * tx_cap
        r = REPOE[nome] if PONTAS[u] else 0.0
        repos = (at_ant + at_nov) * r * tk_util * MARG
        repos_C = desloc * at_ant * r * tk_util * MARG
        cen[nome] = dict(cap_ef=tx_cap, perda_sessoes=perda_ses, perda_captacao=perda_cap, repos=repos, at_livres=at_ant + at_nov, at_livres_C=desloc * at_ant,
                         B=eco_B - perda_ses - perda_cap + repos, B40=eco_B - perda_ses - perda_cap,
                         C=eco_C - perda_C + repos_C, repos_C=repos_C, desloc=desloc, eco_C=eco_C, perda_C=perda_C)
        # ---- situação D: só esta unidade fecha; das clientes que se perderiam, a fração t vai no sábado para a unidade que fica aberta,
        # atendida por esteticistas desta unidade que passam a trabalhar lá (o sábado delas continua: vale-transporte e hora extra seguem)
        t = TRANSF[nome]
        n_y = t * (at_ant + at_nov) / F / (at / n_prof)
        eco_D = eco_B - F * n_y * (vtp + he_prof / n_prof)
        cen[nome].update(t=t, n_y=n_y, eco_D=eco_D, perda_D=(1 - t) * (perda_ses + perda_cap), repos_D=(1 - t) * repos,
                         D=eco_D - (1 - t) * (perda_ses + perda_cap - repos))
    out[u] = dict(fat=fat, at=at, ticket=ticket, margem=margem, n_prof=n_prof, ch_prof=chp, vt_prof_dia=vtp, pessoal_prof=pessoal_prof, pessoal_apoio=pessoal_apoio,
                  he=he_prof + he_apoio, he_prof=he_prof, vt=vt_prof + vt_apoio, vt_prof=vt_prof, op=op, op_ea=op_ea, op_lf=op_lf, custo=custo, resultado=margem - custo,
                  pe=pe, cap=R["max_sab"][0], pe_pct=pe / R["max_sab"][0], ocup_sem=R["at_util_media"] / R["max_util"][0], ocup_sab=at / R["max_sab"][0],
                  ocup_agenda=P["ocup_agenda_sab"], eco_B=eco_B, cen=cen, apoio=APOIO[u], nomes=prof[u]["nomes"],
                  equilibrio_B=eco_B / (F * fat * MARG), fat_por_prof=fat / n_prof, eco_por_prof=vtp + he_prof / n_prof,
                  tk_util=tk_util, pontas=PONTAS[u], vend_novas=vend_novas, at_nova=seg["nova"]["at"])
json.dump(dict(unidades=out, premissas=dict(F=F, ENC=ENC, DSR=DSR, VAR=VAR, MARG=MARG, H_ABERTA=H_ABERTA, EA_HORA=EA_HORA, OP_EA=OP_EA, OP_LF=OP_LF, TAXAS=TAXAS, REPOE=REPOE, PONTAS=PONTAS, TRANSF=TRANSF)), open("viab_modelo.json", "w"), ensure_ascii=False, indent=1, default=str)

f = lambda v: f"{v:,.0f}".replace(",", ".")
print(f"margem {MARG:.0%}")
for u, o in out.items():
    print(f"\n== {u}: fat/sáb {f(o['fat'])} | margem {f(o['margem'])} | equipe: {o['n_prof']:.1f} prof × 4h a R$ {o['ch_prof']:.2f}/h = {f(o['pessoal_prof'])}; apoio {f(o['pessoal_apoio'])}; HE {f(o['he'])}; VT {f(o['vt'])}; op {f(o['op'])} | custo {f(o['custo'])} | resultado {f(o['resultado'])}")
    print(f"   PE {o['pe']:.1f} atend = {o['pe_pct']:.0%} da capacidade ({o['cap']}) | ocup semana {o['ocup_sem']:.0%} sáb {o['ocup_sab']:.0%} agenda {o['ocup_agenda']}% | eco B/mês {f(o['eco_B'])} = {o['equilibrio_B']:.1%} da margem do sábado")
    print(f"   faturado por profissional no sábado {f(o['fat_por_prof'])} x economia por profissional a menos {o['eco_por_prof']:.0f}")
    for c, r in o["cen"].items():
        print(f"   {c:10} B: {f(r['B']):>7} (perda sessões {f(r['perda_sessoes'])}, captação {f(r['perda_captacao'])}, reposição {f(r['repos'])}; sem realocar {f(r['B40'])})   C: {f(r['C']):>7} (desloc {r['desloc']:.0%}, eco {f(r['eco_C'])}, perda {f(r['perda_C'])}, reposição {f(r['repos_C'])}) | D: {f(r['D'])} (t {r['t']:.0%}, prof na outra unidade {r['n_y']:.1f}, eco {f(r['eco_D'])})")
tot = lambda k: sum(o[k] for o in out.values())
print("\nTOTAL fat", f(tot("fat")), "custo", f(tot("custo")), "resultado/sáb", f(tot("resultado")), "por mês", f(tot("resultado") * F), "eco B/mês", f(tot("eco_B")))
for c in TAXAS:
    print(c, "B", f(sum(o["cen"][c]["B"] for o in out.values())), "C", f(sum(o["cen"][c]["C"] for o in out.values())),
          "| ruas B", f(sum(o["cen"][c]["B"] for u, o in out.items() if u != "Norte Shopping")), "C", f(sum(o["cen"][c]["C"] for u, o in out.items() if u != "Norte Shopping")))
for u in UN: print(u, [(n[:20], c, s, w) for n, c, s, w in prof[u]["nomes"]])
