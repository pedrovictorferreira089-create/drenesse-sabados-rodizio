"""Relatório de viabilidade do rodízio de 50% aos sábados (proposta da diretoria): esteticistas em turmas alternadas,
recepção e ASG onde dá, nas quatro unidades. Números de rodizio.py (rodizio.json), do modelo dos sábados (modelo_rodizio.json),
da margem real por unidade (custos_reais.py) e da agenda dos próximos sábados (agenda_sabados.py). Tudo em ../dados."""
import html
import json
import math
import os

S = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(S, "..", "dados")
ld = lambda n: json.load(open(os.path.join(DADOS, n), encoding="utf-8"))
RZ, M, V, CR, AG = ld("rodizio.json"), ld("modelo_rodizio.json"), ld("viab.json"), ld("custos_reais.json"), ld("agenda_sabados.json")
MU, P = M["unidades"], M["premissas"]
UN = ["Petrópolis", "Lagoa Nova", "Capim Macio", "Norte Shopping"]
PE_, LN_, CM_, NOR = UN
FASE1 = [LN_, NOR]
SCS = ("otimista", "central", "pessimista")
F = P["F"]
# margem por atendimento: real por unidade (comissão, imposto, cartão e insumos); o rodizio.json foi calculado com MARG_BASE
MG = {u: CR[u]["margem"] for u in UN}
MG_TOT = CR["TOTAL"]["margem"]
CRT = sum(CR[u]["cartao"] * CR[u]["fat_mes"] for u in UN) / sum(CR[u]["fat_mes"] for u in UN)
for u in UN:
    RZ[u]["futuro"] = AG["unidades"][u]
esc = html.escape


# ---------------------------------------------------------------- formatação pt-BR
def num(v, d=0):
    s = f"{abs(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" if v < 0 and round(abs(v), d) > 0 else "") + s


def brl(v, d=0):
    return ("−" if v < 0 and round(abs(v), d) > 0 else "") + "R$\u00a0" + num(abs(v), d)


def sbrl(v, d=0):
    if round(v, d) == 0:
        return "R$\u00a00"
    return ("+" if v > 0 else "−") + "R$\u00a0" + num(abs(v), d)


def mil(v, d=1):
    return ("−" if v < 0 else "") + f"R$\u00a0{num(abs(v) / 1000, d)}\u00a0mil"


def pct(v, d=0):
    return num(v, d) + "%"


def dm(iso):
    a, m, d = iso.split("-")
    return f"{d}/{m}"


# ---------------------------------------------------------------- números canônicos (cada parcela arredondada uma vez)
C = {}
for u in UN:
    r, m = RZ[u], MU[u]
    MARG, k = MG[u], MG[u] / P["MARG_BASE"]
    c = dict(ea=round(r["eco_ap"]))
    for s in SCS:
        x = r["cen"][s]["com"]
        ee, pe, rp = round(x["eco"]), round(x["perda"] * k), round(x["repos"] * k)
        c[s] = dict(ee=ee, pe=pe, rp=rp, res=ee + c["ea"] - pe + rp, folga=ee + c["ea"] - pe, perdidos=x["perdidos"])
    # resultado do sábado hoje, como no estudo anterior
    c["res_mes"] = round((round(V["resumo"][u]["fat_sab_media"] * MARG) - m["custo_sab"]) * F)
    # perda das remarcadas que zera o resultado (cenário central de reposição)
    r_c = P["REPOE"]["central"] if P["PONTAS"][u] else 0.0
    c["empate"] = (c["central"]["ee"] + c["ea"]) / (r["desl_mes"] * MARG * (r["tk_m"] - r_c * m["tk_util"])) * 100
    c["den"] = r["desl_mes"] * MARG * (r["tk_m"] - r_c * m["tk_util"])
    C[u] = c
tot = lambda s, k, us=UN: sum(C[u][s][k] for u in us)
RES = {s: tot(s, "res") for s in SCS}
R1 = {s: tot(s, "res", FASE1) for s in SCS}
FOLGA, FOLGA1 = tot("central", "folga"), tot("central", "folga", FASE1)
EA = sum(C[u]["ea"] for u in UN)
EE, PERDA, REPOS = tot("central", "ee"), tot("central", "pe"), tot("central", "rp")
EMPATE = (EE + EA) / sum(C[u]["den"] for u in UN) * 100
res_hoje = sum(C[u]["res_mes"] for u in UN)
n_hoje, n_dep = sum(RZ[u]["n"] for u in UN), sum(RZ[u]["n_dep"] for u in UN)
at_hoje, at_dep = sum(RZ[u]["at"] for u in UN), sum(RZ[u]["at_dep"] for u in UN)
desl_sab, desl_mes = sum(RZ[u]["desl_at"] for u in UN), sum(RZ[u]["desl_mes"] for u in UN)
fat_desl = sum(RZ[u]["fat_desl_mes"] for u in UN)
ap_hoje = sum(sum(RZ[u]["ap_hoje"].values()) for u in UN)
ap_dep = sum(sum(RZ[u]["ap_novo"].values()) for u in UN)
# agenda já marcada (agenda_sabados.json): clientes que já vêm na semana e agendamentos que passam da metade a partir de 07/11
INICIO = "2026-12-05"
sem = {u: sum(x["tipo"].get("semana", 0) for x in RZ[u]["futuro"]) for u in UN}
cli = {u: sum(sum(x["tipo"].values()) for x in RZ[u]["futuro"]) for u in UN}
sem_pct = {u: sem[u] / cli[u] * 100 for u in UN}
sem_tot = sum(sem.values()) / sum(cli.values()) * 100
remarcar = {u: sum(x["remarcar"] for x in RZ[u]["futuro"] if x["sab"] >= INICIO) for u in UN}
rem_tot = sum(remarcar.values())
SABS = sorted({x["sab"] for u in UN for x in RZ[u]["futuro"]})
part1 = R1["central"] / RES["central"] * 100
risco1 = R1["pessimista"] / RES["pessimista"] * 100
cnt = lambda: None
# horários da semana em que a agenda já passa da escala do RH
PONTAS_TXT = {PE_: "15h às 18h", LN_: "9h às 10h e 17h às 18h", CM_: "8h às 11h e 14h às 18h", NOR: "nenhum: a semana tem horário sobrando"}
APOIO_TXT = {u: f'{RZ[u]["ap_hoje"]["Recepção"]} {"recepcionista" if RZ[u]["ap_hoje"]["Recepção"] == 1 else "recepcionistas"} e {RZ[u]["ap_hoje"]["ASG"]} ASG' for u in UN}
APOIO_NOVO_TXT = {u: (f'{RZ[u]["ap_novo"]["Recepção"]} {"recepcionista" if RZ[u]["ap_novo"]["Recepção"] == 1 else "recepcionistas"} e {RZ[u]["ap_novo"]["ASG"]} ASG'
                      if RZ[u]["ap_novo"] != RZ[u]["ap_hoje"] else "igual") for u in UN}
OPC_FECHA = dict(otimista=1597, central=565, pessimista=-2376)   # estudo anterior (gera_rel6.py, opção pe_cm)
ROD_ANT = 612                                                    # estudo anterior: rodízio nas três de rua + Norte


# ---------------------------------------------------------------- gráfico e tabelas
def tip_attr(linhas):
    return 'data-tip="' + esc("|".join(linhas)) + '" tabindex="0" aria-label="' + esc(". ".join(linhas)) + '"'


def grafico_faixas(linhas, passo=500):
    """Pontos com a faixa de cenários: [(rótulo, central, pessimista, otimista, cor)]."""
    W, mt, rowh = 720, 34, 36
    pl, pr = 262, 612
    H = mt + rowh * len(linhas) + 26
    mn = min(min(x[1:4]) for x in linhas); mx = max(max(x[1:4]) for x in linhas)
    lo, hi = math.floor(mn / passo) * passo - passo / 2, math.ceil(mx / passo) * passo + passo / 2
    X = lambda v: pl + (v - lo) / (hi - lo) * (pr - pl)
    g = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Resultado mensal do rodízio, em relação a manter o sábado como hoje">']
    for t in range(int(math.ceil(lo / passo) * passo), int(hi) + 1, passo):
        g.append(f'<line class="g-grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{mt - 6}" y2="{H - 24}"/>')
        if t % 1000 == 0:
            rot = "0" if t == 0 else f'{"+" if t > 0 else "−"}{num(abs(t))}'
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
    g.append(f'<text class="t-axis" x="{X(0):.1f}" y="{H - 8}" text-anchor="middle">igual a hoje</text>')
    g.append("</svg>")
    return "".join(g)


def tabela(cab, linhas, cls="", total=None):
    out = [f'<div class="tbl-wrap"><table class="{cls}"><thead><tr>']
    out += [f"<th>{c}</th>" for c in cab]
    out.append("</tr></thead><tbody>")
    for ln in linhas:
        out.append("<tr>" + "".join(f"<td>{c}</td>" for c in ln) + "</tr>")
    if total:
        out.append('<tr class="tot">' + "".join(f"<td>{c}</td>" for c in total) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def faixa(u):
    c = C[u]
    return f'{sbrl(c["central"]["res"])}<span class="rng">de {sbrl(c["pessimista"]["res"])} a {sbrl(c["otimista"]["res"])}</span>'


seta = lambda a, b, d=1: f"{num(a, d)} → {num(b, d)}"
g_res = grafico_faixas([("Rodízio nas quatro unidades", RES["central"], RES["pessimista"], RES["otimista"], "s1"),
                        ("Só Lagoa Nova e Norte Shopping", R1["central"], R1["pessimista"], R1["otimista"], "s2")]
                       + [(u, C[u]["central"]["res"], C[u]["pessimista"]["res"], C[u]["otimista"]["res"], "mute") for u in UN])

linhas_un = [[f"<b>{u}</b>", seta(RZ[u]["n"], RZ[u]["n_dep"]), seta(RZ[u]["at"], RZ[u]["at_dep"]), num(RZ[u]["desl_at"], 1),
              pct(sem_pct[u]), faixa(u)] for u in UN]
tot_un = ["Total", seta(n_hoje, n_dep), seta(at_hoje, at_dep), num(desl_sab, 1), pct(sem_tot),
          f'{sbrl(RES["central"])}<span class="rng">de {sbrl(RES["pessimista"])} a {sbrl(RES["otimista"])}</span>']

linhas_ap = [[f"<b>{u}</b>", APOIO_TXT[u] + (" (estimado)" if u == LN_ else ""), APOIO_NOVO_TXT[u],
              seta(RZ[u]["rec_carga_hoje"], RZ[u]["rec_carga_dep"], 0), seta(RZ[u]["asg_carga_hoje"], RZ[u]["asg_carga_dep"], 0),
              brl(C[u]["ea"])] for u in UN]
tot_ap = ["Total", f"{ap_hoje} pessoas", f"{ap_dep} pessoas", "", "", brl(EA)]

linhas_sem = [[f"<b>{u}</b>", num(RZ[u]["horas_semana"], 1) + " h", num(RZ[u]["desl_at"], 1), PONTAS_TXT[u]] for u in UN]

linhas_conta = [[f"<b>{u}</b>", brl(C[u]["central"]["ee"]), brl(C[u]["ea"]), sbrl(-C[u]["central"]["pe"]), sbrl(C[u]["central"]["rp"]),
                 f'<b>{sbrl(C[u]["central"]["res"])}</b>', pct(C[u]["empate"])] for u in UN]
tot_conta = ["Total", brl(EE), brl(EA), sbrl(-PERDA), sbrl(REPOS), sbrl(RES["central"]), pct(EMPATE)]

TX, RP = P["TAXAS"], P["REPOE"]
linhas_sens = [
    [f'Otimista: {pct(TX["otimista"]["mista"] * 100)} das remarcadas não voltam e {pct(RP["otimista"] * 100)} dos horários livres preenchidos', sbrl(RES["otimista"]), sbrl(R1["otimista"])],
    [f'<b>Central</b>: {pct(TX["central"]["mista"] * 100)} não voltam e {pct(RP["central"] * 100)} preenchidos', f'<b>{sbrl(RES["central"])}</b>', f'<b>{sbrl(R1["central"])}</b>'],
    [f'Pessimista: {pct(TX["pessimista"]["mista"] * 100)} não voltam e {pct(RP["pessimista"] * 100)} preenchidos', sbrl(RES["pessimista"]), sbrl(R1["pessimista"])],
    ["As 4 horas de quem folga não vão para a semana (central)", sbrl(FOLGA), sbrl(FOLGA1)],
]

linhas_opc = [
    ["Manter o sábado como hoje", sbrl(0), "–"],
    ["Rodízio nas quatro unidades", f'<b>{sbrl(RES["central"])}</b>', f'de {sbrl(RES["pessimista"])} a {sbrl(RES["otimista"])}'],
    ["Rodízio só em Lagoa Nova e Norte Shopping", f'<b>{sbrl(R1["central"])}</b>', f'de {sbrl(R1["pessimista"])} a {sbrl(R1["otimista"])}'],
    ["Fechar Petrópolis e Capim Macio (estudo anterior)", sbrl(OPC_FECHA["central"]), f'de {sbrl(OPC_FECHA["pessimista"])} a {sbrl(OPC_FECHA["otimista"])}'],
]

cab_ag = ["Unidade"] + [dm(s) for s in SABS]
linhas_ag = []
for u in UN:
    porsab = {x["sab"]: x for x in RZ[u]["futuro"]}
    cel = []
    for s in SABS:
        x = porsab.get(s)
        cel.append("–" if not x or not x["ag"] else (f'{x["ag"]}<span class="rng">{x["remarcar"]} passam</span>' if x["remarcar"] else f'{x["ag"]}<span class="rng">cabem</span>'))
    linhas_ag.append([f"<b>{u}</b>"] + cel)

r_pe, r_ln, r_cm, r_no = (RZ[u] for u in UN)
css = open(os.path.join(S, "rel3.css"), encoding="utf-8").read()
js = open(os.path.join(S, "rel3.js"), encoding="utf-8").read()
extra = """
table.un2 td { white-space: nowrap; }
table.un2 td:last-child, table.un2 th:last-child { text-align: right; }
table.ap td:nth-child(2), table.ap td:nth-child(3), table.ap th:nth-child(2), table.ap th:nth-child(3) { text-align: left; white-space: normal; min-width: 10rem; }
table.ap td { white-space: nowrap; }
table.sem td:last-child, table.sem th:last-child { text-align: left; white-space: normal; min-width: 14rem; }
table.conta td { white-space: nowrap; }
table.opc2 td:last-child { white-space: nowrap; }
table.opc2 td:first-child { min-width: 14rem; }
table.ag td { white-space: nowrap; }
table.crono td:last-child, table.crono th:last-child { text-align: left; white-space: normal; min-width: 16rem; }
table.crono td:first-child { white-space: nowrap; min-width: 7rem; }
"""
H = []
w = H.append
w(f"""<title>Sábado com Metade da Equipe</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;600;700&family=Source+Sans+3:wght@400;600;700&display=swap">
<style>
{css}
{extra}
</style>
<main class="wrap">
<header class="top">
  <p class="eyebrow">Drenesse · novembro de 2026</p>
  <h1>Sábado com metade da equipe</h1>
  <p class="sub">Estudo de viabilidade da proposta de rodízio: cada esteticista trabalha um sábado sim, outro não, nas quatro unidades. Base: os 13 sábados de 04/07 a 26/09/2026 e a agenda já marcada até {dm(SABS[-1])}. Margem com os custos reais de comissão, imposto, cartão e insumos. Resultados por mês, em relação a manter o sábado como hoje.</p>
</header>

<section class="decisao" aria-labelledby="h-decisao">
  <p class="eyebrow">Recomendação</p>
  <h2 id="h-decisao" class="veredito">Começar por Lagoa Nova e Norte Shopping em {dm(INICIO)} e levar o rodízio para Capim Macio e Petrópolis depois de quatro sábados.</h2>
  <p class="lead">Cada esteticista passa a ter um sábado de folga a cada dois, sem mudar o salário. A recepção, a limpeza e a semana dão conta da mudança, e o resultado continua positivo: no cenário central, o rodízio nas quatro unidades deixa <strong>{sbrl(RES["central"])} por mês</strong>, e só em Lagoa Nova e no Norte Shopping, {sbrl(R1["central"])}, com um quarto do risco.</p>
  <div class="cards3 cards4">
    <article class="sc sc-a"><p class="sc-k">Rodízio nas quatro unidades</p><p class="sc-v">{sbrl(RES["central"])}<small> por mês</small></p>
      <p class="sc-r">de {sbrl(RES["pessimista"])} a {sbrl(RES["otimista"])}</p></article>
    <article class="sc sc-a"><p class="sc-k">Etapa 1 · Lagoa Nova e Norte Shopping</p><p class="sc-v">{sbrl(R1["central"])}<small> por mês</small></p>
      <p class="sc-r">de {sbrl(R1["pessimista"])} a {sbrl(R1["otimista"])}</p></article>
    <article class="sc"><p class="sc-k">Se as 4 horas não forem para a semana</p><p class="sc-v">{sbrl(FOLGA)}<small> por mês</small></p>
      <p class="sc-r">nas quatro unidades, cenário central</p></article>
    <article class="sc"><p class="sc-k">Limite de perda</p><p class="sc-v">{pct(EMPATE)}<small> das remarcadas</small></p>
      <p class="sc-r">acima disso, o rodízio dá prejuízo</p></article>
  </div>
  <div class="porque">
    <h3>Por quê</h3>
    <ol>
      <li><strong>O salário não muda.</strong> As 4 horas do sábado de quem folga passam para a semana. Economizam-se o vale-transporte e a hora extra: {brl(EE)} por mês das esteticistas e {brl(EA)} da recepção e da limpeza.</li>
      <li><strong>Metade do sábado muda de dia.</strong> Com metade das esteticistas, cerca de {num(desl_sab)} atendimentos por sábado vão para a semana ({num(desl_mes)} por mês, {mil(fat_desl)} de faturado).</li>
      <li><strong>A maioria dessas clientes já vem na semana.</strong> Das clientes marcadas para os próximos oito sábados, {pct(sem_tot)} foram atendidas em dia útil desde junho. Se {pct(TX["central"]["mista"] * 100)} das remarcadas deixarem de vir, perdem-se {brl(PERDA)} de margem por mês. Voltam {brl(REPOS)}, porque as horas levadas para a semana atendem clientes nas pontas, onde hoje falta esteticista.</li>
      <li><strong>Petrópolis e Capim Macio são as mais apertadas.</strong> O sábado delas está quase lotado e o ticket é alto: cada cliente perdida pesa mais. Lagoa Nova e Norte Shopping têm folga e dão {pct(part1)} do ganho com {pct(risco1)} do risco. Por isso começar por elas e medir.</li>
    </ol>
  </div>
</section>

<section class="kpis" aria-label="O sábado com o rodízio">
  <div class="tile"><span class="lab">Esteticistas por sábado</span><span class="val">{seta(n_hoje, n_dep)}</span><span class="det">média das quatro unidades</span></div>
  <div class="tile"><span class="lab">Atendimentos por sábado</span><span class="val">{seta(at_hoje, at_dep, 0)}</span><span class="det">cerca de {num(desl_sab)} passam para a semana</span></div>
  <div class="tile"><span class="lab">Recepção e ASG por sábado</span><span class="val">{ap_hoje} → {ap_dep}</span><span class="det">Petrópolis e Lagoa Nova passam a alternar</span></div>
  <div class="tile"><span class="lab">Agendamentos a remarcar</span><span class="val">{rem_tot}</span><span class="det">já marcados de {dm(INICIO)} a {dm(SABS[-1])} que passam da metade ({remarcar[LN_]} em Lagoa Nova, {remarcar[CM_]} em Capim Macio)</span></div>
</section>

<section class="sec" id="resultado" aria-labelledby="h-res">
  <div class="sec-h"><h2 id="h-res">Resultado por mês</h2></div>
  <article class="panel">
    <header><h3>Em relação a manter o sábado como hoje</h3><p class="cap">O ponto marca o cenário central; a linha vai do cenário pessimista ao otimista. À esquerda do zero, perda.</p></header>
    <div class="legend"><span><i class="sw-dot bg-s1"></i>Quatro unidades</span><span><i class="sw-dot bg-s2"></i>Etapa 1</span><span><i class="sw-dot bg-mute"></i>Cada unidade</span></div>
    <p class="dica-rolagem">Deslize o gráfico para os lados para ver todas as faixas.</p><div class="svgbox rolagem">{g_res}</div>
  </article>
</section>

<section class="sec" id="unidades" aria-labelledby="h-un">
  <div class="sec-h"><h2 id="h-un">Cada unidade</h2></div>
  {tabela(["Unidade", "Esteticistas por sábado", "Atendimentos por sábado", "Vão para a semana, por sábado", "Clientes marcadas que já vêm na semana", "Resultado por mês"], linhas_un, cls="small un2", total=tot_un)}
  <ul class="lst prose">
    <li><strong>Petrópolis</strong>: agenda do sábado {pct(MU[PE_]["ocup_agenda"])} ocupada e ticket de {brl(MU[PE_]["ticket"])}. Metade dos atendimentos muda de dia, e o resultado fica praticamente igual ao de hoje ({sbrl(C[PE_]["central"]["res"])}). Limite de perda: {pct(C[PE_]["empate"])} das remarcadas.</li>
    <li><strong>Lagoa Nova</strong>: o melhor resultado ({sbrl(C[LN_]["central"]["res"])}). É onde a recepção e a limpeza mais diminuem, de 2 recepcionistas e 2 ASG para 1 de cada. Limite de perda: {pct(C[LN_]["empate"])}.</li>
    <li><strong>Capim Macio</strong>: o sábado mais cheio (agenda {pct(MU[CM_]["ocup_agenda"])} ocupada) e o maior faturado. Resultado de {sbrl(C[CM_]["central"]["res"])}; limite de perda de {pct(C[CM_]["empate"])}. A semana já é cheia nas pontas.</li>
    <li><strong>Norte Shopping</strong>: a agenda do sábado tem horário sobrando ({pct(MU[NOR]["ocup_agenda"])}), então só 1 em cada 3 atendimentos muda de dia ({sbrl(C[NOR]["central"]["res"])}). O sábado de lá continua no prejuízo: de {sbrl(C[NOR]["res_mes"])} para {sbrl(C[NOR]["res_mes"] + C[NOR]["central"]["res"])} por mês.</li>
  </ul>
</section>

<section class="sec" id="apoio" aria-labelledby="h-ap">
  <div class="sec-h"><h2 id="h-ap">Recepção e ASG dão conta</h2>
    <p class="lead">Basta 1 recepcionista e 1 ASG por sábado nas unidades de rua. Capim Macio já atende {num(r_cm["at"])} clientes por sábado assim; com o rodízio, nenhuma unidade passa de {num(max(RZ[u]["rec_carga_dep"] for u in UN))} atendimentos por recepcionista.</p></div>
  {tabela(["Unidade", "Hoje no sábado", "Com o rodízio", "Atendimentos por recepcionista", "Atendimentos por ASG", "Economia por mês"], linhas_ap, cls="small ap", total=tot_ap)}
  <ul class="lst prose">
    <li><strong>Petrópolis e Lagoa Nova</strong>: as recepcionistas, e as ASG de Lagoa Nova, também passam a vir um sábado sim, outro não. Cada uma fica com o mesmo volume de hoje ou menos.</li>
    <li><strong>Capim Macio</strong>: já tem só uma recepcionista e uma ASG no sábado. Não dá para cortar, mas o volume delas cai pela metade.</li>
    <li><strong>Norte Shopping</strong>: as duas recepcionistas continuam, porque a loja abre das 10h às 22h e uma só não cobre o dia. A ASG trabalha 4 horas e também continua.</li>
    <li><strong>Remarcação</strong>: fica com a recepção, nos dias úteis. Com o rodízio nas quatro unidades a partir de {dm(INICIO)}, são {rem_tot} agendamentos já marcados que passam da metade: menos de {math.ceil(rem_tot / 10)} ligações por dia de 23/11 a 04/12, somando as unidades. Na etapa 1, só os {remarcar[LN_]} de Lagoa Nova.</li>
  </ul>
  <p class="note">A economia é o vale-transporte e a parte da hora extra de quem deixa de vir. O salário não muda: as horas do sábado vão para a semana, como as das esteticistas. Recepção de Lagoa Nova estimada: ela não aparece no arquivo de ponto.</p>
</section>

<section class="sec" id="semana" aria-labelledby="h-sem">
  <div class="sec-h"><h2 id="h-sem">A semana absorve as clientes</h2>
    <p class="lead">Quem folga no sábado trabalha as 4 horas na semana. Essas horas precisam entrar nos horários mais cheios, que são os que a cliente do sábado procura: começo da manhã e fim da tarde.</p></div>
  {tabela(["Unidade", "Horas que vão para a semana, por semana", "Atendimentos que vão para a semana, por semana", "Horários da semana em que já falta esteticista"], linhas_sem, cls="small sem")}
  <p class="note">Horários em que a agenda passa da escala do RH (julho a setembro). Sugestão: em vez de 48 minutos a mais todo dia, 1 hora a mais em quatro dias. Assim cabe uma sessão inteira.</p>
</section>

<section class="sec" id="conta" aria-labelledby="h-conta">
  <div class="sec-h"><h2 id="h-conta">A conta, por mês</h2></div>
  {tabela(["Unidade", "Economia com esteticistas", "Economia com recepção e ASG", "Margem das clientes que não voltam", "Horários da semana preenchidos", "Resultado", "Limite de perda"], linhas_conta, cls="small conta", total=tot_conta)}
  <p class="note">Cenário central. Economia: vale-transporte e hora extra de quem folga. Margem perdida: {pct(TX["central"]["mista"] * 100)} das clientes remarcadas deixam de vir, vezes o ticket delas e a margem real da unidade (de {pct(min(MG.values()) * 100, 1)} a {pct(max(MG.values()) * 100, 1)}). Horários preenchidos: {pct(RP["central"] * 100)} dos horários que essas clientes deixam livres na semana vão para clientes das pontas (no Norte Shopping, nenhum, porque a semana de lá já tem horário sobrando).</p>
  <h3>E se as premissas estiverem erradas?</h3>
  {tabela(["Caso (por mês)", "Quatro unidades", "Lagoa Nova e Norte"], linhas_sens, cls="small sens")}
</section>

<section class="sec" id="implantar" aria-labelledby="h-imp">
  <div class="sec-h"><h2 id="h-imp">Como implantar</h2></div>
  <ol class="todo">
    <li><b>Montar as turmas A e B</b><span>Metade das esteticistas de cada unidade em cada turma, equilibradas por nível e por vendas. A unidade não fica sem supervisora (sênior ou comercial) no sábado: onde só uma trabalha aos sábados, ela não entra no rodízio; onde há duas ou mais, elas se alternam, uma em cada turma. As sêniores fecham 1 em cada 3 planos vendidos no sábado.</span></li>
    <li><b>Fazer o acordo de compensação</b><span>Na semana sem sábado, as 4 horas vão para os dias úteis, nos horários mais cheios, com no máximo 10 horas por dia. Acordo escrito, validado com a contabilidade. Estagiárias: no máximo 6 horas por dia e 30 por semana.</span></li>
    <li><b>Abrir no Belle só a agenda da turma do dia</b><span>Assim o sábado fica com metade dos horários, e os novos agendamentos já vão para a semana.</span></li>
    <li><b>Remarcar com critério</b><span>Primeiro as clientes que já vêm na semana. Ficam no sábado as avaliações, as clientes novas e quem só pode no sábado. Quem faz sessão toda semana no sábado pode manter a esteticista: um sábado sim, outro não, e a outra sessão num dia útil.</span></li>
    <li><b>Ajustar recepção e ASG</b><span>1 recepcionista e 1 ASG por sábado nas unidades de rua; no Norte Shopping, 2 recepcionistas e 1 ASG.</span></li>
    <li><b>Medir toda segunda</b><span>Por unidade: clientes remarcadas que vieram na semana, faltas e faturado do sábado e da semana. Se mais de {pct(EMPATE)} das remarcadas deixarem de vir, rever.</span></li>
  </ol>
  <h3>Cronograma</h3>
  {tabela(["Quando", "O quê"], [
      ["Até 20/11 (sex)", "Turmas A e B das quatro unidades e acordo de compensação com a contabilidade"],
      ["23/11 (seg)", f"Comunicar a equipe. Em Lagoa Nova e no Norte Shopping, abrir no Belle só a agenda da turma nos sábados a partir de {dm(INICIO)}"],
      ["23/11 a 04/12", f"Recepção remarca os agendamentos que passam da metade ({remarcar[LN_]} em Lagoa Nova; no Norte Shopping, todos cabem)"],
      [f"{dm(INICIO)} (sáb)", "Primeiro sábado do rodízio em Lagoa Nova e Norte Shopping"],
      ["Toda segunda", "Relatório das remarcações por unidade"],
      ["29/12 (ter)", f"Avaliar os quatro primeiros sábados (05/12 a 26/12). Se a perda ficar abaixo de {pct(EMPATE)}, levar o rodízio para Capim Macio e Petrópolis a partir de 09/01/2027"],
  ], cls="small crono")}
</section>

<section class="sec" id="premissas" aria-labelledby="h-prem">
  <div class="sec-h"><h2 id="h-prem">Premissas</h2></div>
  <ul class="lst prose">
    <li><b>Base</b>: a mesma do estudo dos sábados (Belle, contas pagas, RH e folha de ponto).</li>
    <li><b>Margem real de {pct(MG_TOT * 100, 1)} sobre o faturado</b> (de {pct(MG[NOR] * 100, 1)} no Norte Shopping a {pct(MG[CM_] * 100, 1)} em Capim Macio). Do valor de cada atendimento saem:
      comissão de {pct(CR[PE_]["comissao"] * 100)}; imposto de {pct(CR[PE_]["imposto"] * 100)} (Simples);
      taxa de cartão de {pct(CRT * 100, 1)}, porque cerca de 8 em cada 10 reais entram no cartão, quase tudo parcelado em 7 a 12 vezes, e a taxa efetiva das maquininhas foi de {pct(CR["TOTAL"]["taxa_maquininha"] * 100, 1)} em agosto e setembro;
      e insumos de {pct(CR["TOTAL"]["insumos"] * 100, 1)}, medidos nas transferências do estoque e nas compras de insumo dos últimos 12 meses, sem os produtos de revenda.
      A versão anterior usava 71%, com insumos de 10% e impostos e taxas de 12% estimados.</li>
    <li><b>Equipe conferida no Belle em 12/11</b>: nos últimos sete sábados com atendimento (19/09 a 07/11; em 03/10 todos os agendamentos foram desmarcados), atenderam em média 29,2 esteticistas e 4,5 sêniores por sábado nas quatro unidades, 33,7 pessoas no total, contra 33,6 na base do estudo. Quase sempre há uma só sênior por unidade no sábado. Com ela fora do rodízio, ficam cerca de 2 pessoas a mais no sábado (18,6 em vez de 16,8) e o resultado muda menos de R$ 15 por mês.</li>
    <li><b>Atendimentos que mudam de dia</b>: os que não cabem nos minutos de metade das esteticistas, pela agenda média do sábado.</li>
    <li><b>Clientes que deixam de vir</b>: {pct(TX["otimista"]["mista"] * 100)}, {pct(TX["central"]["mista"] * 100)} e {pct(TX["pessimista"]["mista"] * 100)} das remarcadas (otimista, central e pessimista), a mesma taxa usada para as clientes que também vêm na semana.</li>
    <li><b>Agenda dos próximos sábados</b>: consultada no Belle em {dm(AG["consulta"])}. Cliente "que já vem na semana" é a que teve atendimento em dia útil desde 01/06.</li>
    <li><b>Mudança em relação ao estudo anterior</b>: lá o rodízio aparecia com {sbrl(ROD_ANT)} por mês. Agora as clientes novas ficam garantidas no sábado, então mais clientes antigas vão para a semana, e entra a economia da recepção e da limpeza.</li>
  </ul>
</section>

<section class="sec anexos" id="anexos" aria-labelledby="h-anx">
  <div class="sec-h"><h2 id="h-anx">Anexos</h2><p class="note">Clique para abrir.</p></div>
  <details><summary>A · Agenda já marcada nos próximos sábados</summary>
    {tabela(cab_ag, linhas_ag, cls="small ag")}
    <p class="note">Agendamentos marcados ou confirmados em {dm(AG["consulta"])} e quantos passam da metade dos minutos de hoje. A agenda dos sábados mais distantes ainda vai encher. 21/11 é feriado em Natal: Capim Macio e Norte Shopping não têm agendamentos.</p>
  </details>
  <details><summary>B · O que diz a lei</summary>
    <ul class="lst">
      <li><b>Compensação do sábado</b>: na semana sem sábado, as 4 horas vão para os dias úteis, com acordo de compensação escrito (CLT, art. 59, e Súmula 85 do TST). Limite de 10 horas por dia.</li>
      <li><b>Folga sem compensar</b>: é permitida, mantendo o salário, mas as horas do sábado deixam de existir e o rodízio passa a dar {sbrl(FOLGA)} por mês.</li>
      <li><b>Estagiárias</b>: no máximo 6 horas por dia e 30 por semana (Lei 11.788/2008).</li>
    </ul>
    <p class="note">Não substitui a validação da contabilidade e da convenção coletiva.</p>
  </details>
</section>
</main>
<div class="tip" id="tip" hidden></div>
<script>
{js}
</script>
""")
out = "".join(H)
open(os.path.join(S, "..", "relatorios", "rodizio_sabados.html"), "w", encoding="utf-8").write(out)
print("ok", len(out), "bytes")
print("RES", RES, "R1", R1, "folga", FOLGA, FOLGA1, "EA", EA, "EE", EE, "perda", PERDA, "repos", REPOS, "empate", round(EMPATE, 1))
print("empate u", {u: round(C[u]["empate"], 1) for u in UN}, "res_mes", {u: C[u]["res_mes"] for u in UN}, res_hoje)
print("sem", {u: round(sem_pct[u]) for u in UN}, round(sem_tot), "remarcar", remarcar, "part1", round(part1), "risco1", round(risco1))
