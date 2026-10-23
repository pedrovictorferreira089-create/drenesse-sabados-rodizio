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
       ("tres", "Fechar as três unidades de rua", "nenhuma", BR),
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
parecer = {PE_: "Fechar na etapa 1", CM_: "Fechar na etapa 2, se a etapa 1 confirmar as premissas",
           LN_: "Manter aberta: recebe no sábado as clientes das outras duas", NOR: "Manter aberta, com rodízio das funcionárias"}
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
  <p class="eyebrow">Drenesse · Estudo dos sábados · outubro de 2026</p>
  <h1>Sábados com a escala 5x2</h1>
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
      <li><strong>O sábado se paga hoje.</strong> Nas unidades de rua, ele deixa {sbrl(res_mes_ruas)} por mês depois de todos os custos. A ideia de fechar vem da escala 5x2, e não de prejuízo.</li>
      <li><strong>Quem só vem no sábado pesa pouco.</strong> São {so_cli} clientes, {pct(so_fat / TI["total"]["fat"] * 100)} do faturado do sábado, com ticket de {brl(TI["so_sab_sem_hist"]["ticket"], 2)} a {brl(TI["so_sab_com_hist"]["ticket"], 2)}, abaixo do dia útil ({brl(tk_util, 2)}).</li>
      <li><strong>Quem vale muito já vem na semana.</strong> {TI["mista"]["cli"]} clientes fazem {pct(TI["mista"]["fat"] / TI["total"]["fat"] * 100)} do faturado do sábado, com ticket de {brl(TI["mista"]["ticket"], 2)}. Das {CR["cli"]} clientes de Crioturbo ({pct(CR["pct"])} do faturado), {CR["por_tipo"]["mista"]} estão nesse grupo.</li>
      <li><strong>As horas do sábado viram atendimento na semana.</strong> Nas pontas do dia útil falta esteticista, e não cliente: depois das 17h ficam {PT[PE_]["h17"][0]} das {PT[PE_]["clt"]} esteticistas em Petrópolis e {PT[CM_]["h17"][0]} das {PT[CM_]["clt"]} em Capim Macio. Levando para lá as 4 horas do sábado, as duas unidades recuperam {brl(rep_pc)} de margem por mês.</li>
      <li><strong>A maioria das clientes novas consegue vir na semana.</strong> Os planos vendidos a clientes novas no sábado são fechados na unidade, depois da avaliação ({CAPT["TOTAL"]["na_unidade"]["planos"]} de {CAPT["TOTAL"]["na_unidade"]["planos"] + CAPT["TOTAL"]["a_distancia"]["planos"]}). Mas, depois da compra, {pct(ses_util)} das sessões dessas clientes foram em dia útil. Por isso estimamos perder cerca de {pct(cap_ef_c)} dessas vendas, e não metade.</li>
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
  {tabela(["Unidade", "Atendimentos por sábado", "Faturado por sábado", "Ticket médio", "Custo do sábado", "Resultado do sábado por mês", "Fechar só esta (por mês)", "Parecer"], linhas_un, cls="small un")}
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
  <details><summary>C · E se as premissas estiverem erradas?</summary>
    {tabela(["Caso (por mês)", "Fechar Petrópolis e Capim Macio", "Fechar só Petrópolis", "Fechar as três", "Norte: rodízio"], linhas_sens, cls="small sens")}
  </details>
  <details><summary>D · As pontas do dia útil</summary>
    {tabela(["Unidade", "Esteticistas na escala", "Às 8h", "Às 17h", "Às 18h", "Minutos além da escala por dia (julho)", "Hora extra em dia útil por pessoa (julho)"], linhas_pontas, cls="small nw")}
    <p class="note">Escala da planilha de horários do RH (sem estagiárias) e folha de ponto de julho. A falta de esteticista nesses horários foi confirmada com as unidades.</p>
  </details>
  <details><summary>E · O que diz a lei</summary>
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
