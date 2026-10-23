import json, sys, datetime as dt
sys.path.insert(0, "/home/user/Claude")
from openpyxl import Workbook
from openpyxl.styles import Alignment, PatternFill, Font
from openpyxl.utils import get_column_letter
from belle_sabados import F, FB, FH, FI, FT, HEAD, SUB, TOT, BOX, BRL, INT, CENTER, cabecalho, larguras

E = json.load(open("equipe_sabado.json")); B = json.load(open("sab_prof.json"))
SJ = ["2026-07-04", "2026-07-11", "2026-07-18", "2026-07-25"]
SAB13 = sorted(dt.date(2026, 9, 26) - dt.timedelta(weeks=i) for i in range(13))
UN = ["Petrópolis", "Lagoa Nova", "Capim Macio", "Norte Shopping", "Administrativo"]
HM = "[h]:mm"
AJUSTE = {"SIBELI FLORENCIO DE OLIVEIRA N": ("SIBELE FLORÊNCIO", 1768.0, "planilha (salário-base)"),
          "EMILLY DA SILVA RODRIGUES": ("EMILLY RODRIGUES", 1000.0, "planilha (salário-base) – confirmar: no ponto consta esteticista")}
pess = E["pessoas"]
from casar_nomes import melhor
FOL = json.load(open("folha_liquida.json"))
ALIAS = {"YANNYE THAYNNARA FERNANDE…": "YANNYE FERNANDES DE OLIVEIRA"}
na_folha = lambda n: ALIAS.get(n) or melhor(n, list(FOL))
fora = [p["nome"] for p in pess if not na_folha(p["nome"])]
pess = [p for p in pess if na_folha(p["nome"])]
for p in pess:
    if p["nome"] in AJUSTE:
        p["cad"], p["salario"], p["fonte"] = AJUSTE[p["nome"]]
ordem = lambda p: (UN.index(p["unidade"]) if p["unidade"] in UN else 9, p["nome"])
pess.sort(key=ordem)
WRAP = Alignment(wrap_text=True, vertical="top")
AMAR = PatternFill("solid", fgColor="FCE4D6")

def cel(ws, r, c, v, fmt=None, bold=False, fill=None, wrap=False):
    x = ws.cell(r, c, v); x.font = FB if bold else F; x.border = BOX
    if fmt: x.number_format = fmt
    if fill: x.fill = fill
    if wrap: x.alignment = WRAP
    return x

wb = Workbook()
wr = wb.active; wr.title = "Resumo"
wh = wb.create_sheet("HE sábados julho")
wc = wb.create_sheet("Belle x Ponto julho")
wa = wb.create_sheet("Agenda Belle 13 sábados")

# ---------------- HE por colaboradora (julho)
cols = ["Colaboradora (ponto)", "Unidade", "Cargo no ponto", "Nome na planilha RH", "Salário-base (R$)", "Fonte do salário", "Escala de sábado",
        "Sábados trabalhados", "Horas trabalhadas nos sábados", "HE 50% 04/07", "HE 50% 11/07", "HE 50% 18/07", "HE 50% 25/07", "HE 50% total", "HE 100% total",
        "Valor da hora (salário ÷ 220)", "Valor da HE (R$)", "Observação"]
cabecalho(wh, 1, cols)
r = 2
for p in pess:
    s = p["sab"]
    he = [s.get(d, {}).get("he1", 0) / 1440 for d in SJ]
    obs = []
    if p["estagio"]: obs.append("Estágio: hora a mais não é hora extra pela lei do estágio; valor não calculado")
    if "confirmar" in (p["fonte"] or ""): obs.append("Confirmar salário/cargo")
    if p["nome"].startswith("CÉLIA"): obs.append("Escala de estágio com 44h semanais (limite legal do estágio é 30h)")
    vals = [p["nome"], p["unidade"], p["cargo_ponto"], p["cad"], p["salario"], p["fonte"], p["escala"],
            sum(1 for d in SJ if s.get(d, {}).get("trab")), sum(s.get(d, {}).get("trab", 0) for d in SJ) / 1440, *he,
            f"=SUM(J{r}:M{r})", sum(s.get(d, {}).get("he2", 0) for d in SJ) / 1440,
            f'=IF(E{r}="","",E{r}/220)',
            "" if p["estagio"] else f'=IF(E{r}="","",(N{r}*24*1.5+O{r}*24*2)*P{r})', "; ".join(obs)]
    fm = [None, None, None, None, BRL, None, None, INT, HM, HM, HM, HM, HM, HM, HM, BRL, BRL, None]
    for c, (v, f) in enumerate(zip(vals, fm), 1):
        cel(wh, r, c, v, f, fill=AMAR if (c == 18 and v) else None, wrap=c in (18,))
    r += 1
NH = r - 1
for c, v, f in ((1, "TOTAL", None), (8, f"=SUM(H2:H{NH})", INT), (9, f"=SUM(I2:I{NH})", HM), (10, f"=SUM(J2:J{NH})", HM), (11, f"=SUM(K2:K{NH})", HM),
                (12, f"=SUM(L2:L{NH})", HM), (13, f"=SUM(M2:M{NH})", HM), (14, f"=SUM(N2:N{NH})", HM), (15, f"=SUM(O2:O{NH})", HM), (17, f"=SUM(Q2:Q{NH})", BRL)):
    cel(wh, r, c, v, f, bold=True, fill=TOT)
larguras(wh, [34, 15, 20, 20, 12, 22, 16, 10, 11, 9, 9, 9, 9, 10, 10, 11, 12, 48])
wh.freeze_panes = "B2"; wh.auto_filter.ref = f"A1:R{NH}"; wh.row_dimensions[1].height = 45

# ---------------- Belle x Ponto (julho)
cols = ["Colaboradora (ponto)", "Profissional no Belle", "Unidade", "Sábado", "Agenda no Belle", "Horário no Belle (1º – último)", "Ponto: entrada – saída",
        "Ponto: ocorrência", "Horas trabalhadas", "HE 50%", "Situação"]
cabecalho(wc, 1, cols)
r = 2
div = 0
for p in pess:
    b = p["belle"]
    for d in SJ:
        s = p["sab"].get(d, {})
        bd = (B.get(b) or {}).get("dias", {}).get(d) if b else None
        jan = (B.get(b) or {}).get("janela", {}).get(d) if b else None
        ag = f'{bd.get("Atendido", 0)} atendidos, {bd.get("Falhou", 0)} faltas' if bd else ("sem agenda" if b else "não atende no Belle")
        trab = s.get("trab", 0)
        if b and bd and trab: sit = "OK – agenda e ponto"
        elif b and bd and not trab: sit = "Divergência: agenda no Belle sem ponto"
        elif b and trab: sit = "Ponto sem agenda no Belle"
        elif trab: sit = "Trabalhou (função sem agenda)"
        else: sit = "Não trabalhou"
        div += sit.startswith("Divergência")
        vals = [p["nome"], b or "–", p["unidade"], dt.date.fromisoformat(d), ag, " – ".join(jan) if jan else "", f'{s.get("ent")} – {s.get("sai")}' if trab else "",
                s.get("ocorr", ""), trab / 1440, s.get("he1", 0) / 1440, sit]
        fm = [None, None, None, "DD/MM/YYYY", None, None, None, None, HM, HM, None]
        for c, (v, f) in enumerate(zip(vals, fm), 1):
            cel(wc, r, c, v, f, fill=AMAR if (c == 11 and sit.startswith("Divergência")) else None)
        r += 1
larguras(wc, [34, 34, 15, 11, 22, 16, 16, 26, 10, 9, 36])
wc.freeze_panes = "B2"; wc.auto_filter.ref = f"A1:K{r - 1}"; wc.row_dimensions[1].height = 30

# ---------------- Agenda Belle 13 sábados
ponto_de = {v: k for k, v in E["belle_ponto"].items() if v}
cols = ["Profissional no Belle", "Unidade", "Sábados com agenda"] + [d.strftime("%d/%m") for d in SAB13] + ["Está na folha de ponto de julho?", "Está na última folha paga?"]
cabecalho(wa, 1, cols)
r = 2
lista = sorted([(b, x) for b, x in B.items() if x["dias"]], key=lambda t: (UN.index(max(t[1]["unidades"], key=t[1]["unidades"].get)), -len(t[1]["dias"]), t[0]))
for b, x in lista:
    un = max(x["unidades"], key=x["unidades"].get)
    marc = []
    for d in SAB13:
        c = x["dias"].get(str(d))
        marc.append(c.get("Atendido", 0) if c else "")
    vals = [b, un, f'=COUNT(D{r}:P{r})', *marc, "sim" if E["belle_ponto"].get(b) else "não", "sim" if melhor(b, list(FOL)) else "não (desconsiderada)"]
    for c, v in enumerate(vals, 1):
        cel(wa, r, c, v, INT if 3 <= c <= 16 else None, fill=AMAR if (c >= 17 and v.startswith("não")) else None)
    r += 1
cel(wa, r, 1, "Nas colunas dos sábados: nº de atendimentos da profissional no dia (em branco = sem agenda).", None).font = FI
larguras(wa, [38, 15, 10] + [7] * 13 + [14, 18])
wa.freeze_panes = "B2"; wa.row_dimensions[1].height = 30

# ---------------- Resumo
wr["A1"], wr["A2"] = "Equipe dos sábados e hora extra – julho/2026", "Fonte: agenda do Belle (quem atendeu), folha de ponto Zorya de julho e última folha paga"
wr["A1"].font, wr["A2"].font = FT, FI
hdr = ["Unidade", "Pessoas que trabalharam em sábados", "Sábados-pessoa trabalhados", "Horas trabalhadas nos sábados", "HE 50% nos sábados",
       "HE 100% nos sábados", "Valor da HE (R$, CLT)", "HE média por sábado", "Valor médio da HE por sábado (R$)"]
cabecalho(wr, 4, hdr)
rng = lambda c: f"'HE sábados julho'!${c}$2:${c}${NH}"
r = 5
for u in UN:
    vals = [u, f'=COUNTIFS({rng("B")},A{r},{rng("H")},">0")', f'=SUMIF({rng("B")},A{r},{rng("H")})', f'=SUMIF({rng("B")},A{r},{rng("I")})',
            f'=SUMIF({rng("B")},A{r},{rng("N")})', f'=SUMIF({rng("B")},A{r},{rng("O")})', f'=SUMIF({rng("B")},A{r},{rng("Q")})', f"=E{r}/4", f"=G{r}/4"]
    for c, (v, f) in enumerate(zip(vals, [None, INT, INT, HM, HM, HM, BRL, HM, BRL]), 1):
        cel(wr, r, c, v, f)
    r += 1
vals = ["TOTAL"] + [f"=SUM({get_column_letter(c)}5:{get_column_letter(c)}{r - 1})" for c in range(2, 10)]
for c, (v, f) in enumerate(zip(vals, [None, INT, INT, HM, HM, HM, BRL, HM, BRL]), 1):
    cel(wr, r, c, v, f, bold=True, fill=TOT)
notas = ["Como ler",
         "• O sábado faz parte da jornada contratada (escala de 44h: seg–sex + 4h no sábado). Só o que passa da escala do dia vira hora extra (HE 50%).",
         "• Valor da HE = horas × (salário-base ÷ 220) × 1,5. Não inclui reflexo no DSR, FGTS e INSS: o Financeiro deve confirmar a regra e se a HE é paga ou vai para o banco de horas.",
         "• Estagiárias: hora além da escala não é hora extra pela lei do estágio; as horas aparecem, mas sem valor.",
         "• Médias por sábado = total de julho ÷ 4 sábados (04, 11, 18 e 25/07).",
         "• Só entram colaboradoras que estão na última folha paga (" + ", ".join(fora) + " foram desconsideradas).",
         "• Quem atende no Belle mas não está nesta folha (outro CNPJ ou desligada) aparece na aba 'Agenda Belle 13 sábados' marcado em laranja."]
for i, t in enumerate(notas):
    c = wr.cell(r + 2 + i, 1, t); c.font = FB if i == 0 else F
larguras(wr, [18, 14, 14, 14, 12, 12, 14, 12, 16])
wr.row_dimensions[4].height = 45
wb.calculation.fullCalcOnLoad = True
out = sys.argv[1]
wb.save(out)
print("ok", out, "linhas HE", NH - 1, "divergências", div)
