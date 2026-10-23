"""Gera o relatório de viabilidade dos sábados (HTML), versão 5 (enxuta): escala 5x2, custos de consumo medidos nas contas pagas,
comissão pela política de metas, Norte Shopping em rodízio e fechamento parcial das unidades de rua (situação D).
Todos os números do texto vêm dos arquivos de cálculo, para não haver digitação manual."""
import html
import json
import math
import os

import openpyxl

S = os.path.dirname(os.path.abspath(__file__))
ld = lambda n: json.load(open(os.path.join(S, n), encoding="utf-8"))
R, M, IMP, PT, S2 = ld("rel3.json"), ld("viab_modelo.json"), ld("imp.json"), ld("pontas_resumo.json"), ld("viab_seg2.json")
U, T, P = R["unidades"], R["total"], R["premissas"]
MU = M["unidades"]
UN = ["Petrópolis", "Lagoa Nova", "Capim Macio", "Norte Shopping"]
RUAS = UN[:3]
NOR = "Norte Shopping"
ANT = ("mista", "so_sab_com_hist", "so_sab_sem_hist")
SCS = ("otimista", "central", "pessimista")
F = P["F"]
esc = html.escape
PLANILHA = "/home/user/Claude/Faturamento_Sabados_Drenesse.xlsx"


# ---------------------------------------------------------------- formatação pt-BR
def num(v, d=0):
    s = f"{abs(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" if v < 0 and round(abs(v), d) > 0 else "") + s


def brl(v, d=0):
    return ("−" if v < 0 and round(abs(v), d) > 0 else "") + "R$ " + num(abs(v), d)


def sbrl(v, d=0):
    if round(v, d) == 0:
        return "R$ 0"
    return ("+" if v > 0 else "−") + "R$ " + num(abs(v), d)


def mil(v, d=1, sinal=False):
    s = num(abs(v) / 1000, d)
    pre = ("+" if v > 0 else "−" if v < 0 else "") if sinal else ("−" if v < 0 else "")
    return f"{pre}R$ {s} mil"


def pct(v, d=0):
    return num(v, d) + "%"


def var_pct(a, b):
    """Diferença percentual de a em relação a b, com sinal."""
    v = (a / b - 1) * 100
    return ("+" if v > 0 else "−") + pct(abs(v))


# ---------------------------------------------------------------- números canônicos
# Cada parcela é arredondada uma única vez; resultados e totais são somas dessas parcelas,
# para que tudo o que aparece no relatório feche exatamente.
MARG = P["MARG"]
C = {}
for u in UN:
    m = MU[u]
    c = dict(fat=U[u]["fat"], at=U[u]["at"], ticket=U[u]["ticket"], cap=U[u]["cap"], prof=U[u]["equipe"]["prof"],
             pp=round(m["pessoal_prof"]), pa=round(m["pessoal_apoio"]), he=round(m["he"]), vt=round(m["vt"]),
             opea=round(m["op_ea"]), oplf=round(m["op_lf"]))
    c["custo"] = c["pp"] + c["pa"] + c["he"] + c["vt"] + c["opea"] + c["oplf"]
    c["margem"] = round(c["fat"] * MARG)
    c["res"] = c["margem"] - c["custo"]
    c["res_mes"] = round(c["res"] * F)
    c["margem_mes"] = round(c["margem"] * F)
    c["pe"] = c["custo"] / (c["ticket"] * MARG)
    c["pe_pct"] = c["pe"] / c["cap"] * 100
    c["vtm"], c["hem"], c["opm"] = round(c["vt"] * F), round(c["he"] * F), round(c["opea"] * F)
    c["eco_B"] = c["vtm"] + c["hem"] + c["opm"]
    c["fat_por_prof"] = c["fat"] / c["prof"]
    c["eco_por_prof"] = round(m["eco_por_prof"])
    for sc in SCS:
        x = m["cen"][sc]
        ps, pc, rep = round(x["perda_sessoes"]), round(x["perda_captacao"]), round(x["repos"])
        ec, pC, rC = round(x["eco_C"]), round(x["perda_C"]), round(x["repos_C"])
        sy, pD, rD = round(m["eco_B"] - x["eco_D"]), round(x["perda_D"]), round(x["repos_D"])
        c[sc] = dict(ps=ps, pc=pc, rep=rep, B=c["eco_B"] - ps - pc + rep, B40=c["eco_B"] - ps - pc,
                     ecoC=ec, pC=pC, repC=rC, C=ec - pC + rC, C40=ec - pC, desloc=x["desloc"],
                     sy=sy, ecoD=c["eco_B"] - sy, pD=pD, rD=rD, D=c["eco_B"] - sy - pD + rD, ny=x["n_y"], t=x["t"])
    C[u] = c
tot = lambda k, us=UN: sum(C[u][k] for u in us)
tsc = lambda sc, k, us=UN: sum(C[u][sc][k] for u in us)

BR = {s: tsc(s, "B", RUAS) for s in SCS}                 # fechar as três unidades de rua
CRU = {s: tsc(s, "C", RUAS) for s in SCS}                # rodízio nas três unidades de rua
CN = {s: C[NOR][s]["C"] for s in SCS}                    # rodízio no Norte Shopping (em todas as opções)
DU = {u: {s: C[u][s]["D"] for s in SCS} for u in RUAS}  # fechar só esta unidade, clientes indo para a que fica aberta
BR_c, BR_p, BR_o = BR["central"], BR["pessimista"], BR["otimista"]
B40R_c = tsc("central", "B40", RUAS)
PE_, LN_, CM_ = RUAS
OPC = [("tres", "Fechar as três unidades de rua", "Só o Norte Shopping", BR),
       ("pe_ln", "Fechar Petrópolis e Lagoa Nova", "Capim Macio e Norte Shopping", {s: DU[PE_][s] + DU[LN_][s] for s in SCS}),
       ("pe_cm", "Fechar Petrópolis e Capim Macio", "Lagoa Nova e Norte Shopping", {s: DU[PE_][s] + DU[CM_][s] for s in SCS}),
       ("pe", "Fechar só Petrópolis", "Lagoa Nova, Capim Macio e Norte Shopping", DU[PE_]),
       ("rod", "Não fechar: rodízio nas três", "Todas, com metade da equipe", CRU)]
OP = {k: v for k, _, _, v in OPC}
PLANO = {k: {s: v[s] + CN[s] for s in SCS} for k, _, _, v in OPC}
eco_B_ruas = tot("eco_B", RUAS)
psR, pcR, repR = tsc("central", "ps", RUAS), tsc("central", "pc", RUAS), tsc("central", "rep", RUAS)
res_mes = tot("res_mes"); res_mes_ruas = tot("res_mes", RUAS)
TX, REP, TR = P["TAXAS"], P["REPOE"], P["TRANSF"]
cP = C[PE_]["central"]


# captação que zera o resultado de fechar (as demais premissas no cenário central)
def empate_captacao(us):
    k = w = v = 0.0
    tx, r0 = TX["central"], REP["central"]
    for u in us:
        m, seg = MU[u], S2[u]
        r = r0 if P["PONTAS"][u] else 0.0
        at_ant = F / 13 * sum(seg[s]["at"] * tx[s] for s in ANT)
        k += m["eco_B"] - m["cen"]["central"]["perda_sessoes"] + at_ant * r * m["tk_util"] * MARG
        w += F / 13 * seg["nova"]["at"] * r * m["tk_util"] * MARG
        v += F / 13 * m["vend_novas"] * MARG
    return k / (v - w) * 100, (v - w) / 10


emp_ruas, custo_10pp = empate_captacao(RUAS)
emp_u = {u: empate_captacao([u])[0] for u in UN}

# ---------------------------------------------------------------- dados descritivos
seg = T["seg"]
TI = IMP["tipos"]; FX = IMP["faixas"]; CC = IMP["concentracao"]; CR = IMP["crioturbo"]; SV = IMP["sem_valor"]; IU = IMP["unidades"]
tk_util = IMP["ticket_util"]["TOTAL"]; tk_sab = TI["total"]["ticket"]
fat_sab_tot = sum(C[u]["fat"] for u in UN)
so_cli = TI["so_sab_com_hist"]["cli"] + TI["so_sab_sem_hist"]["cli"]; so_at = TI["so_sab_com_hist"]["at"] + TI["so_sab_sem_hist"]["at"]
so_fat = TI["so_sab_com_hist"]["fat"] + TI["so_sab_sem_hist"]["fat"]
so_marg_mes = so_fat / 13 * F * MARG
alta_cli = FX["muito_alta"]["cli"] + FX["alta"]["cli"]; alta_fat = FX["muito_alta"]["fat"] + FX["alta"]["fat"]
alta_so = sum(FX[f]["por_tipo"][s]["cli"] for f in ("muito_alta", "alta") for s in ("so_sab_com_hist", "so_sab_sem_hist"))
novas_dia_util = T["novas_util"] / 64
novas_por_sab = T["novas_sab"] / 13
manha = {u: R["horas"][u] for u in UN}
ganho_manha = {u: (manha[u]["manha_sab"] / manha[u]["manha_util"] - 1) * 100 for u in UN}
ticket_tot = T["fat_13"] / T["at_13"]
nf = R["norte_faixas"]
norte_ate14 = nf["até 14h"] / (nf["até 14h"] + nf["14h em diante"]) * 100
prof_folha = {u: len(U[u]["equipe"]["nomes"]) for u in UN}
LN, CM, PE = manha["Lagoa Nova"], manha["Capim Macio"], manha["Petrópolis"]
NS = U[NOR]
razao = [C[u]["margem"] / C[u]["custo"] for u in RUAS]
vend_novas_u = {u: U[u]["vendas_novas_13"] for u in UN}

# planilha dos sábados (2º anexo): atendimentos, faturado e faltas por unidade
wb = openpyxl.load_workbook(PLANILHA, read_only=True, data_only=True)
XL = {}
for r in wb["Atendimentos"].iter_rows(min_row=2, values_only=True):
    if r[0]:
        x = XL.setdefault(r[0], dict(at=0, fat=0.0, faltas=0)); x["at"] += 1; x["fat"] += r[10] or 0
for r in wb["Faltas"].iter_rows(min_row=2, values_only=True):
    if r[0]:
        XL.setdefault(r[0], dict(at=0, fat=0.0, faltas=0))["faltas"] += 1
xl_tot = dict(at=sum(x["at"] for x in XL.values()), fat=sum(x["fat"] for x in XL.values()), faltas=sum(x["faltas"] for x in XL.values()))
dif_ln = U["Lagoa Nova"]["fat_13"] - XL["Lagoa Nova"]["fat"]
assert all(XL[u]["at"] == U[u]["at_13"] for u in UN) and abs(dif_ln - 86.67) < 0.01
assert all(abs(XL[u]["fat"] - U[u]["fat_13"]) < 0.01 for u in UN if u != "Lagoa Nova")
LASER = XL["Laser"]
tk_u = {u: U[u]["fat_13"] / U[u]["at_13"] for u in UN}
tku_util = {u: IMP["ticket_util"][u] for u in UN}
mixg = lambda u, k, g, c: IU[u][k]["grupos"].get(g, {}).get(c, 0)


# ---------------------------------------------------------------- gráficos
def tip_attr(linhas):
    return 'data-tip="' + esc("|".join(linhas)) + '" tabindex="0" aria-label="' + esc(". ".join(linhas)) + '"'


def grafico_horas(u):
    h = R["horas"][u]
    hs, util, sab = h["horas"], h["util"], h["sab"]
    W, H, ml, mr, mt, mb = 340, 190, 30, 10, 12, 30
    x0, x1 = hs[0], hs[-1]
    ymax = 10
    X = lambda x: ml + (x - x0) / (x1 - x0) * (W - ml - mr)
    Y = lambda y: mt + (1 - y / ymax) * (H - mt - mb)
    g = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Atendimentos por hora em {esc(u)}: sábado e média de segunda a sexta">']
    for t in (0, 5, 10):
        g.append(f'<line class="g-grid" x1="{ml}" x2="{W - mr}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>'
                 f'<text class="t-axis" x="{ml - 6}" y="{Y(t) + 4:.1f}" text-anchor="end">{t}</text>')
    g.append(f'<line class="g-axis" x1="{ml}" x2="{W - mr}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/>')
    for x in hs:
        if (x - x0) % 2 == 0:
            g.append(f'<text class="t-axis" x="{X(x):.1f}" y="{H - 10}" text-anchor="middle">{x}h</text>')
    pu = " ".join(f"{X(x):.1f},{Y(v):.1f}" for x, v in zip(hs, util))
    g.append(f'<polyline class="ln-mute" points="{pu}"/>')
    abertas = [(x, v) for x, v in zip(hs, sab) if v >= 0.2]
    ps = " ".join(f"{X(x):.1f},{Y(v):.1f}" for x, v in abertas)
    g.append(f'<polyline class="ln-s1" points="{ps}"/>')
    for x, v in abertas:
        g.append(f'<circle class="dot-s1" cx="{X(x):.1f}" cy="{Y(v):.1f}" r="4"/>')
    passo = (W - ml - mr) / (x1 - x0)
    for x, vu, vs in zip(hs, util, sab):
        linhas = [f"{u} · {x}h", f"Sábado: {num(vs, 1)} atendimentos por hora" if vs >= 0.2 else "Sábado: fechado nesse horário",
                  f"Média de segunda a sexta: {num(vu, 1)}"]
        g.append(f'<rect class="hit" x="{X(x) - passo / 2:.1f}" y="{mt}" width="{passo:.1f}" height="{H - mt - mb}" {tip_attr(linhas)}/>')
    g.append("</svg>")
    return "".join(g)


def grafico_pares(titulo_aria, linhas, fmt, cores=("s1", "dim"), maximo=None):
    """Barras horizontais em pares: [(rótulo, valor1, valor2, dica1, dica2)]."""
    m = maximo or max(max(a, b) for _, a, b, _, _ in linhas)
    out = [f'<div class="pairs-h" role="img" aria-label="{esc(titulo_aria)}">']
    for rot, a, b, ta, tb in linhas:
        out.append(f'<div class="ph-row"><div class="ph-lab">{esc(rot)}</div><div class="ph-bars">')
        for v, cor, t in ((a, cores[0], ta), (b, cores[1], tb)):
            w = max(0.5, v / m * 78)
            out.append(f'<div class="ph-line" {tip_attr(t)}><span class="ph-bar bg-{cor}" style="width:{w:.1f}%"></span><span class="ph-val">{fmt(v)}</span></div>')
        out.append("</div></div>")
    out.append("</div>")
    return "".join(out)


def barras(titulo_aria, linhas, fmt, ref=None, maximo=None):
    """Barras horizontais simples: [(rótulo, subtítulo, valor, cor, dica)]; ref = valor da linha tracejada."""
    m = maximo or max(max(v for _, _, v, _, _ in linhas), ref or 0)
    out = [f'<div class="bars-h" role="img" aria-label="{esc(titulo_aria)}">']
    for rot, sub, v, cor, dica in linhas:
        w = max(0.5, v / m * 78)
        refh = f'<span class="bh-ref" style="left:{ref / m * 78:.1f}%"></span>' if ref else ""
        out.append(f'<div class="bh-row"><div class="bh-lab">{esc(rot)}{f"<small>{esc(sub)}</small>" if sub else ""}</div>'
                   f'<div class="bh-track" {tip_attr(dica)}>{refh}<span class="bh-bar bg-{cor}" style="width:{w:.1f}%"></span><span class="bh-val">{fmt(v)}</span></div></div>')
    out.append("</div>")
    return "".join(out)


def grafico_opcoes(linhas):
    """Pontos com a faixa de cenários: [(rótulo, central, pessimista, otimista, cor)]."""
    W, mt, rowh = 720, 34, 36
    pl, pr = 262, 612            # área do gráfico; à esquerda os rótulos, à direita a coluna de valores
    H = mt + rowh * len(linhas) + 26
    mn = min(min(x[1:4]) for x in linhas); mx = max(max(x[1:4]) for x in linhas)
    lo, hi = math.floor(mn / 1000) * 1000 - 500, math.ceil(mx / 1000) * 1000 + 500
    X = lambda v: pl + (v - lo) / (hi - lo) * (pr - pl)
    g = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Resultado mensal de cada opção para as unidades de rua, em relação a manter">']
    ult = math.floor(hi / 1000) * 1000
    for t in range(math.ceil(lo / 1000) * 1000, hi + 1, 1000):
        g.append(f'<line class="g-grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{mt - 6}" y2="{H - 24}"/>')
        if t % 3000 == 0 or t == ult:
            rot = "0" if t == 0 else f'{"+" if t > 0 else "−"}{num(abs(t) / 1000)} mil'
            g.append(f'<text class="t-axis" x="{X(t):.1f}" y="{mt - 14}" text-anchor="middle">{rot}</text>')
    g.append(f'<text class="t-axis" x="{W - 4}" y="{mt - 14}" text-anchor="end">central</text>')
    g.append(f'<line class="g-zero" x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{mt - 6}" y2="{H - 24}"/>')
    for i, (rot, c, pe, ot, cor) in enumerate(linhas):
        y = mt + rowh * i + rowh / 2
        if i:
            g.append(f'<line class="g-sep" x1="0" x2="{W}" y1="{y - rowh / 2:.1f}" y2="{y - rowh / 2:.1f}"/>')
        g.append(f'<text class="t-lab" x="4" y="{y + 4:.1f}">{esc(rot)}</text>')
        g.append(f'<line class="whisk" x1="{X(pe):.1f}" x2="{X(ot):.1f}" y1="{y:.1f}" y2="{y:.1f}"/>'
                 f'<line class="whisk" x1="{X(pe):.1f}" x2="{X(pe):.1f}" y1="{y - 5:.1f}" y2="{y + 5:.1f}"/>'
                 f'<line class="whisk" x1="{X(ot):.1f}" x2="{X(ot):.1f}" y1="{y - 5:.1f}" y2="{y + 5:.1f}"/>')
        g.append(f'<circle class="dot-{cor}" cx="{X(c):.1f}" cy="{y:.1f}" r="6"/>')
        g.append(f'<text class="t-val" x="{W - 4}" y="{y + 4:.1f}" text-anchor="end">{sbrl(c)}</text>')
        dica = [rot, f"Cenário central: {sbrl(c)} por mês", f"Pessimista: {sbrl(pe)} · otimista: {sbrl(ot)}"]
        g.append(f'<rect class="hit" x="0" y="{y - rowh / 2:.1f}" width="{W}" height="{rowh}" {tip_attr(dica)}/>')
    g.append(f'<text class="t-axis" x="{X(0):.1f}" y="{H - 8}" text-anchor="middle">igual a manter</text>')
    g.append("</svg>")
    return "".join(g)


# ---------------------------------------------------------------- tabelas
def tabela(cab, linhas, cls="", total=None):
    out = [f'<div class="tbl-wrap"><table class="{cls}"><thead><tr>']
    out += [f"<th>{c}</th>" for c in cab]
    out.append("</tr></thead><tbody>")
    for ln in linhas:
        out.append("<tr>" + "".join(f"<td>{c}</td>" for c in ln) + "</tr>")
    for t in ([total] if total and not isinstance(total[0], list) else (total or [])):
        out.append('<tr class="tot">' + "".join(f"<td>{c}</td>" for c in t) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def calc(*paragrafos):
    return '<div class="calc"><p class="calc-h">Como chegamos a esse número</p>' + "".join(f"<p>{p}</p>" for p in paragrafos) + "</div>"


def faixa(c, p, o):
    return f'{sbrl(c)}<span class="rng">de {sbrl(p)} a {sbrl(o)}</span>'


def faixa_u(u, k):
    c = C[u]
    return faixa(c["central"][k], c["pessimista"][k], c["otimista"][k])


# ================================================================ versão enxuta (5): recomendação, opções, unidades, clientes,
# condições e premissas na página; contas detalhadas em anexos recolhidos.
CAPT = ld("captacao.json")
cap_util = CAPT["TOTAL"]["util"]["valor"] / sum(CAPT["TOTAL"][g]["valor"] for g in ("util", "so_sab", "sem_sessao")) * 100
ses_util = CAPT["sessoes_depois"]["util"] / (CAPT["sessoes_depois"]["util"] + CAPT["sessoes_depois"]["sab"]) * 100
cap_ef_c = sum(MU[u]["cen"]["central"]["cap_ef"] * MU[u]["vend_novas"] for u in RUAS) / sum(MU[u]["vend_novas"] for u in RUAS) * 100
cap_ef_o = sum(MU[u]["cen"]["otimista"]["cap_ef"] * MU[u]["vend_novas"] for u in RUAS) / sum(MU[u]["vend_novas"] for u in RUAS) * 100
cap_ef_p = sum(MU[u]["cen"]["pessimista"]["cap_ef"] * MU[u]["vend_novas"] for u in RUAS) / sum(MU[u]["vend_novas"] for u in RUAS) * 100

# ---- opções para as unidades de rua (o Norte Shopping faz rodízio em todas)
OPC = [("pe_cm", "Fechar Petrópolis e Capim Macio", "Lagoa Nova", {s: DU[PE_][s] + DU[CM_][s] for s in SCS}),
       ("pe", "Fechar só Petrópolis", "Lagoa Nova e Capim Macio", DU[PE_]),
       ("pe_ln", "Fechar Petrópolis e Lagoa Nova", "Capim Macio", {s: DU[PE_][s] + DU[LN_][s] for s in SCS}),
       ("tres", "Fechar as três unidades de rua", "nenhuma unidade de rua", BR),
       ("rod", "Não fechar: rodízio nas três", "as três, com metade da equipe", CRU)]
OP = {k: v for k, _, _, v in OPC}
DP, D2b, D2a = OP["pe"], OP["pe_cm"], OP["pe_ln"]
CNc = CN["central"]
rep_pc = cP["rD"] + C[CM_]["central"]["rD"]                       # margem recuperada nas pontas fechando Petrópolis e Capim Macio
ny_pc = cP["ny"] + C[CM_]["central"]["ny"]                          # esteticistas por sábado que vão atender em Lagoa Nova
at_pc = sum(C[u]["central"]["ny"] * MU[u]["at"] / MU[u]["n_prof"] for u in (PE_, CM_))
cor_opc = {"pe_cm": "s1", "pe": "s1", "pe_ln": "s2", "tres": "s2", "rod": "mute"}
g_opc = grafico_opcoes([(rot, v["central"], v["pessimista"], v["otimista"], cor_opc[k]) for k, rot, _, v in OPC])
linhas_opc = [[f"<b>{rot}</b>", aberto, f"<b>{sbrl(v['central'])}</b>", f"de {sbrl(v['pessimista'])} a {sbrl(v['otimista'])}"] for k, rot, aberto, v in OPC]


# ---- sensibilidade (mesmo cálculo e arredondamento das tabelas; os cenários reproduzem os números canônicos)
def caso(marg=MARG, op_mult=1.0, enc=P["ENC"], taxas="central", repoe=None, cap=None, cap_C=0.0, pontas=True, transf=None):
    tx = TX[taxas]
    r_base = REP[taxas] if repoe is None else repoe
    t = TR[taxas] if transf is None else transf
    f_enc = (1 + enc) / (1 + P["ENC"]); out = {}
    for u in UN:
        m, sg = MU[u], S2[u]
        capu = m["cen"][taxas]["cap_ef"] if cap is None else cap
        pp, pa, he = round(m["pessoal_prof"] * f_enc), round(m["pessoal_apoio"] * f_enc), round(m["he"] * f_enc)
        vt, opea, oplf = round(m["vt"]), round(m["op_ea"] * op_mult), round(m["op_lf"] * op_mult)
        custo = pp + pa + he + vt + opea + oplf
        res = round((round(C[u]["fat"] * marg) - custo) * F)
        eco = round(vt * F) + round(he * F) + round(opea * F)
        ps_f = F / 13 * sum(sg[k]["fat"] * tx[k] for k in ANT) * marg
        pc_f = F / 13 * m["vend_novas"] * capu * marg
        at_ant = F / 13 * sum(sg[k]["at"] * tx[k] for k in ANT); at_nov = F / 13 * sg["nova"]["at"] * capu
        r = r_base if (pontas and P["PONTAS"][u]) else 0.0
        rep_f = (at_ant + at_nov) * r * m["tk_util"] * marg
        ecoc = round(F * 0.5 * (m["he_prof"] * f_enc + m["vt_prof"]))
        desl = m["cen"]["central"]["desloc"]
        repc_f = desl * at_ant * r * m["tk_util"] * marg
        n_y = t * (at_ant + at_nov) / F / (m["at"] / m["n_prof"])
        sy = round(F * n_y * (m["vt_prof_dia"] + m["he_prof"] * f_enc / m["n_prof"]))
        out[u] = dict(A=res, B=eco - round(ps_f) - round(pc_f) + round(rep_f), C=ecoc - round(desl * (ps_f + cap_C * pc_f)) + round(repc_f),
                      D=eco - sy - round((1 - t) * (ps_f + pc_f)) + round((1 - t) * rep_f))
    return out


CASOS = [("Cenário central (premissas do relatório)", {}),
         ("Cenário otimista: menos clientes perdidas, pontas 100% preenchidas e 70% aceitam trocar de unidade", dict(taxas="otimista")),
         ("Cenário pessimista: mais clientes perdidas, pontas preenchidas pela metade e 30% aceitam trocar de unidade", dict(taxas="pessimista")),
         ("Metade das vendas a clientes novas perdida (premissa da versão anterior)", dict(cap=0.50)),
         ("Margem de 60%", dict(marg=0.60)),
         ("Margem de 80%", dict(marg=0.80)),
         ("Pontas preenchidas pela metade", dict(repoe=0.5)),
         ("Só 30% das clientes aceitam trocar de unidade", dict(transf=0.3)),
         ("Escala 5x2 de 40 horas: não há horas para levar às pontas", dict(pontas=False))]
SENS = {}
linhas_sens = []
for nome, kw in CASOS:
    r = caso(**kw); SENS[nome] = r
    vals = [r[PE_]["D"] + r[CM_]["D"], r[PE_]["D"], sum(r[u]["B"] for u in RUAS), r[NOR]["C"]]
    linhas_sens.append([esc(nome), f"<b>{sbrl(vals[0])}</b>", sbrl(vals[1]), sbrl(vals[2]), sbrl(vals[3])])
    sc = {"Cenário central": "central", "Cenário otimista": "otimista", "Cenário pessimista": "pessimista"}.get(nome.split(" (")[0].split(":")[0])
    if sc:
        esperado = [D2b[sc], DP[sc], BR[sc], CN[sc]]
        assert vals == esperado, (nome, vals, esperado)
        assert all(r[u]["A"] == C[u]["res_mes"] for u in UN), nome
B40_tres = sum(SENS["Escala 5x2 de 40 horas: não há horas para levar às pontas"][u]["B"] for u in RUAS)
B40_pc = sum(SENS["Escala 5x2 de 40 horas: não há horas para levar às pontas"][u]["D"] for u in (PE_, CM_))
B50_tres = sum(SENS["Metade das vendas a clientes novas perdida (premissa da versão anterior)"][u]["B"] for u in RUAS)
D30_pc = sum(SENS["Só 30% das clientes aceitam trocar de unidade"][u]["D"] for u in (PE_, CM_))

# ---- unidades
parecer = {PE_: "Fechar (etapa 1)", CM_: "Fechar (etapa 2)", LN_: "Manter aberta", NOR: "Rodízio"}
fechar_u = lambda u: (f'{sbrl(C[u]["central"]["D"])}<span class="rng">de {sbrl(C[u]["pessimista"]["D"])} a {sbrl(C[u]["otimista"]["D"])}</span>'
                      if u in RUAS else f'rodízio: {sbrl(CNc)}<span class="rng">de {sbrl(CN["pessimista"])} a {sbrl(CN["otimista"])}</span>')
linhas_un = [[f"<b>{u}</b>", num(XL[u]["at"] / 13, 1), brl(C[u]["fat"]), f'{brl(tk_u[u], 2)}<span class="rng">dia útil: {brl(tku_util[u], 2)}</span>',
              brl(C[u]["custo"]), sbrl(C[u]["res_mes"]), fechar_u(u), parecer[u]] for u in UN]

# ---- clientes
NOME_T = {"mista": "Antigas que também vêm em dia útil", "nova": "Novas (primeiro atendimento a partir de 29/06)",
          "so_sab": "Antigas que só vêm no sábado"}
IMPO = {"mista": "Alta. Já frequentam a semana: risco baixo", "nova": "Alta. Risco na captação",
        "so_sab": "Baixa. Risco alto, mas pesam pouco"}
so = dict(cli=so_cli, at=so_at, fat=so_fat)
linhas_cli = [[NOME_T["mista"], num(TI["mista"]["cli"]), pct(TI["mista"]["fat"] / TI["total"]["fat"] * 100), brl(TI["mista"]["ticket"], 2), IMPO["mista"]],
              [NOME_T["nova"], num(TI["nova"]["cli"]), pct(TI["nova"]["fat"] / TI["total"]["fat"] * 100), brl(TI["nova"]["ticket"], 2), IMPO["nova"]],
              [NOME_T["so_sab"], num(so_cli), pct(so_fat / TI["total"]["fat"] * 100), f'{brl(TI["so_sab_sem_hist"]["ticket"], 2)} a {brl(TI["so_sab_com_hist"]["ticket"], 2)}', IMPO["so_sab"]]]
tot_cli = ["Total", num(TI["total"]["cli"]), "100%", brl(tk_sab, 2), ""]

# ---- anexos
estim = lambda u, v: f'{v}<span class="rng">estimada</span>' if u == NOR else v
lc = [
    ("Profissionais (4 h cada)", lambda u: brl(C[u]["pp"]), brl(tot("pp"))),
    ("Recepção e limpeza", lambda u: brl(C[u]["pa"]), brl(tot("pa"))),
    ("Hora extra", lambda u: brl(C[u]["he"]), brl(tot("he"))),
    ("Vale-transporte", lambda u: brl(C[u]["vt"]), brl(tot("vt"))),
    ("Energia e água", lambda u: estim(u, brl(C[u]["opea"])), brl(tot("opea"))),
    ("Lavanderia e frutas da equipe", lambda u: brl(C[u]["oplf"]), brl(tot("oplf"))),
    ("<b>Custo do sábado</b>", lambda u: f"<b>{brl(C[u]['custo'])}</b>", f"<b>{brl(tot('custo'))}</b>"),
    (f"Margem do sábado ({pct(MARG * 100)} do faturado)", lambda u: brl(C[u]["margem"]), brl(tot("margem"))),
    ("<b>Resultado por sábado</b>", lambda u: f"<b>{sbrl(C[u]['res'])}</b>", f"<b>{sbrl(tot('res'))}</b>"),
    ("Resultado por mês", lambda u: sbrl(C[u]["res_mes"]), sbrl(res_mes)),
]
linhas_custo = [[r] + [f(u) for u in UN] + [t] for r, f, t in lc]
linhas_fecha = [[f"<b>{u}</b>", brl(C[u]["eco_B"]), sbrl(-C[u]["central"]["ps"]), sbrl(-C[u]["central"]["pc"]), sbrl(C[u]["central"]["rep"]),
                 sbrl(C[u]["central"]["B"]), sbrl(-C[u]["central"]["sy"]), f"<b>{sbrl(C[u]['central']['D'])}</b>"] for u in RUAS]
linhas_pontas = [[u, f'{PT[u]["clt"]}', f'{PT[u]["h8"][0]}', f'{PT[u]["h17"][0]}', f'{PT[u]["h18"][0]}', f'{PT[u]["ponto"]["alem"]} min', num(PT[u]["ponto"]["he_pp"], 1) + " h"] for u in RUAS]
COM = ld("comissao.json")
mN, cN = MU[NOR], C[NOR]
apoioN = {a[0]: a for a in mN["apoio"]}
vthe_hoje = round(F * (mN["vt_prof"] + mN["he_prof"]))
vthe_rod = vthe_hoje - cN["central"]["ecoC"]
at_desloc = cN["central"]["desloc"] * cN["at"]
res_rod = cN["res_mes"] + CNc
linhas_norte_hoje = [
    ["Horário de sábado", "Horário do shopping, das 10h às 22h"],
    ["Esteticistas", f'{num(cN["prof"], 1)} por sábado, em média, entre as {len(mN["nomes"])} da folha que trabalham aos sábados; 4 horas cada, a maioria das 10h às 14h'],
    ["Recepção e limpeza", f'{apoioN["Recepção"][1]} recepcionistas (cerca de 7h40 cada, cobrindo das 10h às 22h) e {apoioN["ASG"][1]} ASG (4 horas)'],
    ["Atendimentos", f'{num(cN["at"], 1)} por sábado; {pct(norte_ate14)} antes das 14h; {pct(mixg(NOR, "sab", "sem_valor", "pct_at"))} sem valor (avaliações, cortesias e retornos)'],
    ["Agenda do sábado ocupada", pct(NS["ocup_agenda"])],
    ["Faturado por sábado", brl(cN["fat"])],
    ["Custo por sábado", f'{brl(cN["custo"])}: esteticistas {brl(cN["pp"])}, recepção e limpeza {brl(cN["pa"])}, hora extra {brl(cN["he"])}, vale-transporte {brl(cN["vt"])}, energia e água {brl(cN["opea"])} (estimada) e lavanderia e frutas {brl(cN["oplf"])}'],
    ["<b>Resultado</b>", f'<b>{sbrl(cN["res"])} por sábado, {sbrl(cN["res_mes"])} por mês</b>'],
]
linhas_norte_cmp = [
    ["Esteticistas por sábado", num(cN["prof"], 1), num(cN["prof"] / 2, 1), "cada uma trabalha um sábado sim, outro não"],
    ["Recepção e limpeza", "2 recepcionistas e 1 ASG", "igual", "a loja continua abrindo no horário do shopping"],
    ["Vale-transporte e hora extra das esteticistas (mês)", brl(vthe_hoje), brl(vthe_rod), f"economia de {brl(cN['central']['ecoC'])}"],
    ["Margem perdida com atendimentos que não cabem no sábado (mês)", "–", brl(cN["central"]["pC"]), f"cerca de {num(at_desloc, 1)} atendimentos por sábado mudam de horário ou de dia"],
    ["<b>Resultado do sábado (mês)</b>", f"<b>{sbrl(cN['res_mes'])}</b>", f"<b>{sbrl(res_rod)}</b>", f"<b>{sbrl(CNc)} por mês</b> (de {sbrl(CN['pessimista'])} a {sbrl(CN['otimista'])})"],
]

css = open(os.path.join(S, "rel3.css"), encoding="utf-8").read()
js = open(os.path.join(S, "rel3.js"), encoding="utf-8").read()
H = []
w = H.append
w(f"""<title>Viabilidade dos Sábados</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;600;700&family=Source+Sans+3:wght@400;600;700&display=swap">
<style>
{css}
</style>
<main class="wrap">
<header class="top">
  <p class="eyebrow">Drenesse · outubro de 2026</p>
  <h1>Estudo de viabilidade dos sábados</h1>
  <p class="sub">Os 13 sábados de 04/07 a 26/09/2026, nas quatro unidades. Os resultados são por mês, em relação a manter tudo como hoje.</p>
</header>

<section class="decisao" aria-labelledby="h-decisao">
  <p class="eyebrow">Recomendação</p>
  <h2 id="h-decisao" class="veredito">Fechar Petrópolis e Capim Macio em duas etapas e concentrar o sábado em Lagoa Nova.</h2>
  <p class="lead">Fechar as três unidades de rua custa {mil(-BR["central"])} por mês. Fechar só Petrópolis e Capim Macio, levando para Lagoa Nova as clientes que não conseguem vir na semana, dá <strong>{sbrl(D2b["central"])} por mês</strong> no cenário central. Começar por Petrópolis, que tem o menor risco, e fechar Capim Macio depois de três meses, se os números se confirmarem. O Norte Shopping fica aberto com rodízio das funcionárias.</p>
  <div class="cards3 cards4">
    <article class="sc sc-a"><p class="sc-k">Etapa 1 · Fechar só Petrópolis</p><p class="sc-v">{sbrl(DP["central"])}<small> por mês</small></p>
      <p class="sc-r">de {sbrl(DP["pessimista"])} a {sbrl(DP["otimista"])}</p></article>
    <article class="sc sc-a"><p class="sc-k">Etapa 2 · Fechar também Capim Macio</p><p class="sc-v">{sbrl(D2b["central"])}<small> por mês</small></p>
      <p class="sc-r">de {sbrl(D2b["pessimista"])} a {sbrl(D2b["otimista"])}</p></article>
    <article class="sc"><p class="sc-k">Fechar as três unidades de rua</p><p class="sc-v">{sbrl(BR["central"])}<small> por mês</small></p>
      <p class="sc-r">de {sbrl(BR["pessimista"])} a {sbrl(BR["otimista"])}</p></article>
    <article class="sc"><p class="sc-k">Norte Shopping em rodízio</p><p class="sc-v">{sbrl(CNc)}<small> por mês</small></p>
      <p class="sc-r">de {sbrl(CN["pessimista"])} a {sbrl(CN["otimista"])}</p></article>
  </div>
  <div class="porque">
    <h3>Por quê</h3>
    <ol>
      <li><strong>O sábado se paga hoje.</strong> Nas unidades de rua, ele deixa {sbrl(res_mes_ruas)} por mês depois de todos os custos.</li>
      <li><strong>Quem só vem no sábado pesa pouco.</strong> São {so_cli} clientes, {pct(so_fat / TI["total"]["fat"] * 100)} do faturado do sábado, com ticket de {brl(TI["so_sab_sem_hist"]["ticket"], 2)} a {brl(TI["so_sab_com_hist"]["ticket"], 2)}, abaixo do dia útil ({brl(tk_util, 2)}).</li>
      <li><strong>Quem vale muito já vem na semana.</strong> {TI["mista"]["cli"]} clientes fazem {pct(TI["mista"]["fat"] / TI["total"]["fat"] * 100)} do faturado do sábado, com ticket de {brl(TI["mista"]["ticket"], 2)}. Das {CR["cli"]} clientes de Crioturbo ({pct(CR["pct"])} do faturado), {CR["por_tipo"]["mista"]} estão nesse grupo.</li>
      <li><strong>As horas do sábado viram atendimento na semana.</strong> Nas pontas do dia útil falta esteticista, e não cliente: depois das 17h ficam {PT[PE_]["h17"][0]} das {PT[PE_]["clt"]} esteticistas em Petrópolis e {PT[CM_]["h17"][0]} das {PT[CM_]["clt"]} em Capim Macio. Levando para lá as 4 horas do sábado, as duas unidades recuperam {brl(rep_pc)} de margem por mês.</li>
      <li><strong>A maioria das clientes novas consegue vir na semana.</strong> Os planos vendidos a clientes novas no sábado são fechados na unidade, depois da avaliação ({CAPT["TOTAL"]["na_unidade"]["planos"]} de {CAPT["TOTAL"]["na_unidade"]["planos"] + CAPT["TOTAL"]["a_distancia"]["planos"]}). Mas, depois da compra, {pct(ses_util)} das sessões dessas clientes foram em dia útil. Por isso estimamos perder cerca de {pct(cap_ef_c)} dessas vendas.</li>
      <li><strong>Lagoa Nova deve ficar aberta, mesmo faturando menos que Capim Macio.</strong> É a que mais atende ({num(XL[LN_]["at"] / 13, 1)} atendimentos por sábado) e a que mais vende planos a clientes novas no sábado ({vend_novas_u[LN_]["qtd"]} planos, {mil(vend_novas_u[LN_]["valor"])}). O faturado de Capim Macio vem do Crioturbo, de clientes que já frequentam a semana e remarcam com facilidade.</li>
    </ol>
  </div>
</section>

<section class="kpis" aria-label="O sábado em números">
  <div class="tile"><span class="lab">Faturado médio por sábado</span><span class="val">{brl(fat_sab_tot)}</span><span class="det">{num(T["at_13"] / 13)} atendimentos por sábado nas quatro unidades</span></div>
  <div class="tile"><span class="lab">Ticket médio do sábado</span><span class="val">{brl(tk_sab, 2)}</span><span class="det">contra {brl(tk_util, 2)} no dia útil</span></div>
  <div class="tile"><span class="lab">Resultado do sábado hoje</span><span class="val">{sbrl(res_mes)}</span><span class="det">por mês, nas quatro unidades, depois de todos os custos</span></div>
  <div class="tile"><span class="lab">Clientes novas no sábado</span><span class="val">{T["novas_sab"]}</span><span class="det">{T["vendas_novas_qtd"]} compraram plano no sábado ({mil(T["vendas_novas_13"])})</span></div>
</section>

<section class="sec" id="opcoes" aria-labelledby="h-opc">
  <div class="sec-h"><h2 id="h-opc">As opções para as unidades de rua</h2>
    <p class="lead">Na unidade que fecha, as horas do sábado vão para as pontas do dia útil e as clientes remarcam na semana. As que não conseguem vir na semana podem ir no sábado à unidade que fica aberta, atendidas por esteticistas da unidade fechada. O Norte Shopping faz rodízio em todas as opções ({sbrl(CNc)} por mês).</p></div>
  <article class="panel">
    <header><h3>Resultado por mês, em relação a hoje</h3><p class="cap">O ponto marca o cenário central; a linha vai do cenário pessimista ao otimista. À esquerda do zero, perda.</p></header>
    <div class="legend"><span><i class="sw-dot bg-s1"></i>Recomendado</span><span><i class="sw-dot bg-s2"></i>Outras formas de fechar</span><span><i class="sw-dot bg-mute"></i>Não fechar</span></div>
    <p class="dica-rolagem">Deslize o gráfico para os lados para ver todas as faixas.</p><div class="svgbox rolagem">{g_opc}</div>
  </article>
  {tabela(["Opção", "Fica aberta no sábado", "Por mês (central)", "Faixa"], linhas_opc, cls="small opc")}
</section>

<section class="sec" id="unidades" aria-labelledby="h-un">
  <div class="sec-h"><h2 id="h-un">Cada unidade no sábado</h2></div>
  {tabela(["Unidade", "Atendimentos por sábado", "Faturado por sábado", "Ticket médio", "Custo do sábado", "Resultado do sábado hoje (mês)", "Fechar só esta (mês)", "Parecer"], linhas_un, cls="small un")}
  <ul class="lst prose">
    <li><strong>Petrópolis</strong>: o menor movimento do sábado. O ticket é alto porque o Crioturbo é {pct(mixg(PE_, "sab", "crioturbo", "pct_at"))} dos atendimentos e {pct(mixg(PE_, "sab", "crioturbo", "pct_fat"))} do faturado.</li>
    <li><strong>Capim Macio</strong>: o maior faturado, também puxado pelo Crioturbo ({pct(mixg(CM_, "sab", "crioturbo", "pct_fat"))} do faturado), de clientes que em geral já vêm na semana.</li>
    <li><strong>Lagoa Nova</strong>: o maior número de atendimentos, quase todos de drenagem, com ticket parecido com o do dia útil, e a maior venda a clientes novas.</li>
    <li><strong>Norte Shopping</strong>: o sábado não se paga ({sbrl(C[NOR]["res_mes"])} por mês) e {pct(mixg(NOR, "sab", "sem_valor", "pct_at"))} dos atendimentos não têm valor (avaliações, cortesias e retornos). O rodízio reduz o custo sem perder muitos horários, porque a agenda de sábado de lá fica só {pct(NS["ocup_agenda"])} ocupada.</li>
  </ul>
</section>

<section class="sec" id="clientes" aria-labelledby="h-cli">
  <div class="sec-h"><h2 id="h-cli">Quem vem no sábado</h2></div>
  {tabela(["Tipo de cliente", "Clientes", "% do faturado do sábado", "Ticket no sábado", "Importância"], linhas_cli, cls="small cli", total=tot_cli)}
  <p class="prose">O faturado é concentrado: {CC["top10"]["cli"]} clientes (10% do total) fazem {pct(CC["top10"]["pct"])} do sábado. Outras {SV["cli"]} clientes vieram só para avaliação, sessão experimental ou retorno, sem gerar faturado no sábado, mas {SV["compraram"]} delas compraram plano no período ({mil(SV["planos_valor"])}): o sábado é porta de entrada, e por isso as avaliações das clientes novas precisam continuar.</p>
</section>

<section class="sec" id="condicoes" aria-labelledby="h-cond">
  <div class="sec-h"><h2 id="h-cond">Condições para dar certo</h2></div>
  <ol class="todo">
    <li><b>Manter as 44 horas na escala 5x2</b><span>Com 8h48 de segunda a sexta, as horas do sábado vão para as pontas. Na 5x2 de 40 horas elas somem: fechar Petrópolis e Capim Macio passaria a dar {sbrl(B40_pc)} por mês, e fechar as três, {sbrl(B40_tres)}.</span></li>
    <li><b>Montar a escala das pontas</b><span>Reforçar o fim da tarde, onde a escala tem menos gente. Hoje as esteticistas das unidades de rua já trabalham de {min(PT[u]["ponto"]["alem"] for u in RUAS)} a {max(PT[u]["ponto"]["alem"] for u in RUAS)} minutos por dia além da escala.</span></li>
    <li><b>Levar esteticistas para Lagoa Nova no sábado</b><span>Cerca de {num(ny_pc, 1)} esteticistas por sábado, de Petrópolis e Capim Macio, para cerca de {num(at_pc)} atendimentos a mais. Na 5x2, Lagoa Nova funciona em rodízio com as três equipes.</span></li>
    <li><b>Remanejar primeiro as clientes que mais valem</b><span>As {alta_cli} clientes com ticket acima de R$ 100 fazem {pct(alta_fat / TI["total"]["fat"] * 100)} do faturado do sábado. Oferecer a elas um horário antes de anunciar o fechamento.</span></li>
    <li><b>Manter a captação</b><span>O comercial agenda as avaliações das clientes novas para o sábado de Lagoa Nova ou para as pontas do dia útil.</span></li>
    <li><b>Medir três meses antes da etapa 2</b><span>Quantas clientes remarcaram, quantas foram a Lagoa Nova e como ficaram as vendas a clientes novas. Se só 30% aceitarem trocar de unidade, fechar Petrópolis e Capim Macio passa a dar {sbrl(D30_pc)} por mês.</span></li>
  </ol>
</section>

<section class="sec" id="premissas" aria-labelledby="h-prem">
  <div class="sec-h"><h2 id="h-prem">Premissas principais</h2></div>
  <ul class="lst prose">
    <li><b>Medido</b>: faturado, atendimentos, clientes e vendas (Belle); custos de energia, água, lavanderia e frutas (contas pagas dos últimos 90 dias); equipe, vale-transporte e hora extra (RH e folha de ponto).</li>
    <li><b>Margem de {pct(MARG * 100)}</b>: comissão de {pct(P["VAR"]["comissao"] * 100)} (média da política de metas nas vendas do sábado), insumos de 10% e impostos e taxas de 12% (estimados).</li>
    <li><b>Clientes que deixariam de vir</b> se o sábado fechasse (central): 15% das que também vêm na semana, 50% a 80% das que só vêm no sábado e cerca de {pct(cap_ef_c)} das vendas a clientes novas.</li>
    <li><b>Estimado</b>: {pct(REP["central"] * 100)} dos horários livres nas pontas preenchidos e {pct(TR["central"] * 100)} das clientes que deixariam de vir aceitando ir a outra unidade no sábado.</li>
  </ul>
</section>

<section class="sec anexos" id="anexos" aria-labelledby="h-anx">
  <div class="sec-h"><h2 id="h-anx">Anexos</h2><p class="note">Clique para abrir.</p></div>
  <details><summary>A · Quanto custa um sábado em cada unidade</summary>
    {tabela(["Por sábado", *UN, "Total"], linhas_custo, cls="custo")}
    <p class="note">Energia e água: contas pagas dos últimos 90 dias, divididas pelas horas abertas no mês. No Norte Shopping elas vêm nos encargos do shopping; usamos o custo médio por hora das unidades de rua. Profissionais: salário-base mais {pct(P["ENC"] * 100)} de encargos, pelas 4 horas do sábado. Hora extra: folha de ponto de julho. A comissão de {pct(P["VAR"]["comissao"] * 100)} vem da política de metas: as sêniores fecharam {pct(COM["pct_senior"])} das vendas dos sábados e as esteticistas, {pct(COM["pct_outros"])}.</p>
  </details>
  <details><summary>B · As contas de fechar, unidade por unidade</summary>
    {tabela(["Unidade", "Economia por mês", "Sessões que não migram", "Vendas a clientes novas", "Pontas preenchidas", "Fechar com as três (B)", "Esteticistas que vão à unidade aberta", "Fechar só esta"], linhas_fecha, cls="small nw")}
    <p class="note">Economia: vale-transporte, hora extra, energia e água do sábado. As perdas são o faturado que não volta vezes a margem de {pct(MARG * 100)}. Fechando só uma unidade, metade das clientes que deixariam de vir vai à unidade aberta (as perdas caem pela metade), e o vale-transporte e a hora extra das esteticistas que as atendem lá continuam.</p>
  </details>
  <details><summary>C · O rodízio no Norte Shopping</summary>
    <h3>Como é hoje</h3>
    {tabela(["", "Sábado no Norte Shopping"], linhas_norte_hoje, cls="small norte")}
    <h3>Hoje e com rodízio</h3>
    {tabela(["", "Hoje", "Com rodízio", "Diferença"], linhas_norte_cmp, cls="small norte2")}
    <p class="note">No rodízio, o salário não muda: as 4 horas de quem folga no sábado passam para a semana, e o que deixa de ser gasto é o vale-transporte e a hora extra delas. Com metade das esteticistas, cabem cerca de {pct((1 - cN["central"]["desloc"]) * 100)} dos minutos hoje agendados no sábado. As clientes que não couberem remarcam em outro horário ou na semana, que no Norte Shopping tem horário sobrando; por isso a perda é pequena. Como {pct(norte_ate14)} dos atendimentos acontecem antes das 14h, a escala do rodízio deve concentrar as esteticistas de manhã. Na escala 5x2, quem trabalha no sábado folga um dia útil.</p>
  </details>
  <details><summary>D · E se as premissas estiverem erradas?</summary>
    {tabela(["Caso (por mês)", "Fechar Petrópolis e Capim Macio", "Fechar só Petrópolis", "Fechar as três", "Norte: rodízio"], linhas_sens, cls="small sens")}
  </details>
  <details><summary>E · As pontas do dia útil</summary>
    {tabela(["Unidade", "Esteticistas na escala", "Às 8h", "Às 17h", "Às 18h", "Minutos além da escala por dia (julho)", "Hora extra em dia útil por pessoa (julho)"], linhas_pontas, cls="small nw")}
    <p class="note">Escala da planilha de horários do RH (sem estagiárias) e folha de ponto de julho. A falta de esteticista nesses horários foi confirmada com as unidades.</p>
  </details>
  <details><summary>F · O que diz a lei</summary>
    <ul class="lst">
      <li><b>5x2 com 44 horas</b>: compensação do sábado na semana (8h48 por dia), com acordo de compensação, de preferência escrito (CLT, art. 59, § 6º, e Súmula 85 do TST). Limite de 10 horas por dia.</li>
      <li><b>5x2 com 40 horas</b>: reduzir a jornada mantendo o salário é permitido, mas as horas do sábado deixam de existir. Reduzir jornada e salário só com acordo ou convenção coletiva.</li>
      <li><b>Atender em outra unidade</b>: na mesma cidade não é transferência (CLT, art. 469); o vale-transporte precisa cobrir o novo trajeto. Se as unidades forem CNPJs diferentes, conferir com a contabilidade.</li>
      <li><b>Estagiárias</b>: no máximo 6 horas por dia e 30 por semana (Lei 11.788/2008); ficam fora da compensação de 8h48.</li>
    </ul>
    <p class="note">Não substitui a validação do jurídico, da contabilidade e da convenção coletiva.</p>
  </details>
</section>
</main>
<div class="tip" id="tip" hidden></div>
<script>
{js}
</script>
""")
out = "".join(H)
open(os.path.join(S, "viabilidade_sabados.html"), "w", encoding="utf-8").write(out)
print("ok", len(out), "bytes")
print({k: v for k, v in OP.items()}, "| CN", CN, "| B40", B40_tres, B40_pc, "| B50", B50_tres, "| D30", D30_pc)
print("cap ef", round(cap_ef_o, 1), round(cap_ef_c, 1), round(cap_ef_p, 1), "| util", round(cap_util, 1), "| sessões úteis", round(ses_util, 1), "| rep_pc", rep_pc, "| ny", round(ny_pc, 2), "at", round(at_pc, 1))
