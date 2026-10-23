"""Custo do sábado medido nas contas a pagar de uma unidade (Petrópolis): energia, água, uso interno, lavanderia, frutas da equipe,
e insumos como % do faturado. Base de comparação: estimativa do relatório (R$ 15 por hora aberta, 5 h)."""
import json
M = json.load(open("cp_pet_mensal.json")); R = json.load(open("rel3.json"))["unidades"]["Petrópolis"]
F = 52 / 12
H_UTIL, H_SAB = 12.5, 5                         # horas abertas: 7h30-20h nos dias úteis; sábado de manhã
horas_mes = H_UTIL * 52 * 5 / 12 + H_SAB * F
at_sab = R["at_13"] / 13                        # atendimentos por sábado
JANELA_MESES = 121 / 30.44                      # 8 retiradas de estoque da DOIS A, 23/03 a 08/07 (cada uma cobre ~2 semanas)
FAT_MES, AT_MES = 94310, 1060                   # faturado e atendimentos de Petrópolis por mês na mesma janela (Belle)
energia = M["energia"]["media12"]; agua = M["agua"]["media12"]
uso = sum(M["uso_interno"]["meses"].values()) / JANELA_MESES
insumos = sum(M["insumos_dois_a"]["meses"].values()) / JANELA_MESES
lav_dia = 1806.45 / 151                          # 8 faturas com período informado (151 dias)
lav = lav_dia * 365 / 12
frutas = sum(M["alimentacao"]["meses"][k] for k in ("2026-06", "2026-07", "2026-08", "2026-09")) / 4
h_sab = (6.8 + 3) * 4 * F; h_util = (8.8 * 8 + 5 * 8) * 52 * 5 / 12
share_equipe = h_sab / (h_sab + h_util)
itens = {
    "Energia (solar e Cosern, sem o escritório)": energia / horas_mes * H_SAB,
    "Água (Caern)": agua / horas_mes * H_SAB,
    "Materiais de uso interno (copa, limpeza, higiene)": uso / AT_MES * at_sab,
    "Lavanderia (toalhas, roupões, mantas)": lav / AT_MES * at_sab,
    "Frutas da equipe (Hortifruti)": frutas * share_equipe / F,
}
tot = sum(itens.values())
for k, v in itens.items(): print(f"{k:52} R$ {v:6.2f} por sábado")
print(f"{'TOTAL':52} R$ {tot:6.2f} por sábado (estimativa do relatório: R$ 75,00) | por mês R$ {tot * F:.0f}")
print(f"base: energia R$ {energia:.0f}/mês = R$ {energia / horas_mes:.2f}/h; água R$ {agua:.0f}/mês; uso interno R$ {uso:.0f}/mês = R$ {uso / AT_MES:.2f}/atend.;"
      f" lavanderia R$ {lav:.0f}/mês = R$ {lav / AT_MES:.2f}/atend.; frutas R$ {frutas:.0f}/mês × {share_equipe:.1%}; horas/mês {horas_mes:.1f}; atend./sábado {at_sab:.1f}")
print(f"insumos R$ {insumos:.0f}/mês = {insumos / FAT_MES:.1%} do faturado | uso interno {uso / FAT_MES:.1%}")
fat = 2712.28; custo_atual = 656; op_atual = 75
for nome, marg in (("modelo (68%)", 0.68), ("insumos reais (72,6%)", 1 - 0.10 - insumos / FAT_MES - 0.12), ("insumos reais, sem comissão (~81,6%)", 1 - 0.01 - insumos / FAT_MES - 0.12)):
    custo = custo_atual - op_atual + tot
    A = (fat * marg - custo) * F
    eco = 1023 - op_atual * F + tot * F
    B = eco - 1344 * marg / 0.68
    print(f"{nome:38} margem {marg:.1%} | sábado de Petrópolis R$ {A:,.0f}/mês | fechar Petrópolis R$ {B:,.0f}/mês")
json.dump(dict(itens=itens, total=tot, insumos_pct=insumos / FAT_MES, uso_pct=uso / FAT_MES), open("cp_pet_sabado.json", "w"), ensure_ascii=False, indent=1)
