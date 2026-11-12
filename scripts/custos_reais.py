"""Custos variáveis reais por atendimento (out/2026), por unidade, para a margem do rodízio.
- Insumos: transferências do estoque da DOIS A para a unidade (sem produtos de revenda: cápsulas e chá) + compras diretas de
  insumo de procedimento nas contas a pagar, de ago/25 a jul/26, sobre o valor atendido por mês no Belle (viab.json).
- Cartão: taxa efetiva das maquininhas (operações reais de ago-set/26) x participação do cartão nos recebimentos
  (contas a receber do GestãoClick, 12 meses até 18/09/26). Pix considerado sem taxa.
- Imposto: alíquota efetiva do Simples informada pela empresa (13%). Comissão: 7% (política de metas).
Uso: python3 custos_reais.py <pasta do backup GestãoClick extraído> <planilha das maquininhas .xlsx>"""
import collections
import datetime as dt
import glob
import json
import os
import sys

import openpyxl

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(S, "cp"))
from ler_cp import ler, num  # noqa: E402

BK, MAQ = sys.argv[1], sys.argv[2]
DADOS = os.path.join(S, "..", "dados")
V = json.load(open(os.path.join(DADOS, "viab.json"), encoding="utf-8"))["resumo"]
COMISSAO, IMPOSTO = 0.07, 0.13
# unidade -> (pasta do backup, nome da loja no GestãoClick, abas da planilha das maquininhas)
U = {"Petrópolis": ("petropolis", "PETROPOLIS", ["PETRÓPOLIS"]), "Lagoa Nova": ("lagoa-nova", "LAGOA NOVA", ["LAGOA NOVA 1", "LAGOA NOVA 2"]),
     "Capim Macio": ("capim-macio", "CAPIM MACIO", ["CAPIM MACIO"]), "Norte Shopping": ("north-shopping", "NORTE SHOPP", ["ZONA NORTE"])}
REVENDA = ("CAPSULA", "CÁPSULA", "DRENNESSLIN", "DRENESSLIN", "CHA DRENESSE", "CHÁ")
DIRETO = ("LABORATORIO", "BIODONTO", "MLMED", "MEDGAS", "MERCADO PAGO", "CMV ATACADO", "ESSENCIAL")   # insumo de procedimento comprado fora da DOIS A
INI, FIM = dt.date(2025, 8, 1), dt.date(2026, 7, 31)


def linhas(f):
    ws = openpyxl.load_workbook(f, read_only=True, data_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    cab = [str(c) for c in next(it)]
    return [dict(zip(cab, r)) for r in it if any(r)]


cp = ler(sorted(glob.glob(os.path.join(BK, "*", "contas_pagar", "*.xlsx"))))
cr = ler(sorted(glob.glob(os.path.join(BK, "*", "contas_receber", "*.xlsx"))))
wb = openpyxl.load_workbook(MAQ, read_only=True, data_only=True)
out = {}
for u, (pasta, loja, abas) in U.items():
    # insumos: parte de revenda pelo valor dos itens transferidos; aplicada ao total das transferências da janela
    prod = linhas(os.path.join(BK, pasta, "transferencias", "transferencias_estoque_produtos.xlsx"))
    tot = sum(num(r["Quantidade"]) * num(r["Valor unit."]) for r in prod)
    rev = sum(num(r["Quantidade"]) * num(r["Valor unit."]) for r in prod if any(k in str(r["Produto"]).upper() for k in REVENDA))
    transf = {}
    for r in linhas(os.path.join(BK, pasta, "transferencias", "transferencias_estoques.xlsx")):
        d = dt.datetime.strptime(str(r["Cadastrado em"])[:10], "%d/%m/%Y").date()
        if "DOIS A" in str(r["Loja de origem"]) and loja in str(r["Loja de destino"]) and INI <= d <= FIM:
            transf[r["Codigo"]] = num(r["Valor total"])
    transf_mes = sum(transf.values()) * (1 - rev / tot) / 12
    direto_mes = sum(x["Valor total"] for x in cp if loja in x["Loja"] and x["Situação"] == "Confirmado" and x["Data do vencimento"]
                     and INI <= x["Data do vencimento"] <= FIM
                     and (x["Plano de contas"] == "Materiais utilizados no atendimento"
                          or (x["Plano de contas"] == "Compras Insumos" and any(k in x["Entidade Nome"].upper() for k in DIRETO)))) / 12
    r = V[u]
    fat_mes = r["fat_util_media"] * r["dias_uteis"] / 3 + r["fat_sab_media"] * 52 / 12
    insumos = (transf_mes + direto_mes) / fat_mes
    # cartão
    vend = taxa = 0.0
    for aba in abas:
        it = wb[aba].iter_rows(values_only=True)
        next(it)
        cab = list(next(it))
        for x in it:
            if not x or not x[0] or str(x[0])[2:3] != "/":
                continue
            x = dict(zip(cab, x))
            if x["Status"] == "Finalizada":
                vend += num(x["Valor da transação (R$)"]); taxa += num(x["Total de Taxas (R$)"])
    formas = collections.defaultdict(float)
    for x in cr:
        v = x["Data do vencimento"]
        if loja in x["Loja"] and v and dt.date(2025, 9, 19) <= v <= dt.date(2026, 9, 18) and x["Plano de contas"] != "Ajuste de caixa":
            formas[x["Forma de pagamento"]] += x["Valor total"]
    part = (formas["Cartão de Crédito"] + formas["Cartão de Débito"]) / sum(formas.values())
    cartao = taxa / vend * part
    out[u] = dict(insumos=insumos, insumos_mes=transf_mes + direto_mes, fat_mes=fat_mes, revenda_transf=rev / tot,
                  taxa_maquininha=taxa / vend, vendido_cartao=vend, taxas_cartao=taxa, part_cartao=part, cartao=cartao,
                  comissao=COMISSAO, imposto=IMPOSTO, margem=1 - COMISSAO - IMPOSTO - insumos - cartao)
tot = lambda k: sum(o[k] for o in out.values())
out["TOTAL"] = dict(insumos=tot("insumos_mes") / tot("fat_mes"), taxa_maquininha=tot("taxas_cartao") / tot("vendido_cartao"),
                    margem=sum(o["margem"] * o["fat_mes"] for o in out.values()) / tot("fat_mes"))
json.dump(out, open(os.path.join(DADOS, "custos_reais.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for u, o in out.items():
    print(u, {k: round(v, 4) if isinstance(v, float) else v for k, v in o.items()})
