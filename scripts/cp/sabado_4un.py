"""Custo do sábado medido nas contas pagas dos últimos 90 dias (21/06 a 18/09/2026), nas quatro unidades.
Fora: escritório (ADM), Bosque das Palmeiras e retiradas de estoque da DOIS A (orientação da gestão)."""
import json, pickle, datetime as dt
D = json.load(open("cp90.json")); R = json.load(open("rel3.json"))["unidades"]
t, planos, L, ag = pickle.load(open("auditoria.pkl", "rb"))
UN = {"P": "Petrópolis", "LN": "Lagoa Nova", "CM": "Capim Macio", "NS": "Norte Shopping"}
F = 52 / 12; MES = 90 / 30.44; INI, FIM = dt.date(2026, 6, 21), dt.date(2026, 9, 18)
H = {"P": (12.5, 5), "LN": (12.5, 5), "CM": (11.5, 5), "NS": (12, 12)}            # horas abertas: dia útil, sábado
EQ = {"P": (6.8, 3, 8.8, 5), "LN": (11.1, 4, 13.7, 5), "CM": (8.4, 2, 9.7, 3), "NS": (7.4, 3, 7.9, 3)}  # sáb: prof, apoio; útil: prof, apoio
def soma(u, f): return sum(x["Valor total"] for x in D[u] if f(x)) / MES
out = {}
for u, nome in UN.items():
    at_mes = sum(1 for l in L if l["unidade"] == nome and INI <= l["data"] <= FIM) / MES
    at_sab = R[nome]["at_13"] / 13
    hu, hs = H[u]; horas = hu * 52 * 5 / 12 + hs * F
    de = lambda x: x["Descrição do recebimento"].upper()
    energia = soma(u, lambda x: x["Plano de contas"] == "Água/Energia" and ("SOLAR" in de(x) or "COSERN" in de(x)) and "BOSQUE" not in de(x) and "ADM" not in de(x))
    agua = soma(u, lambda x: x["Plano de contas"] == "Água/Energia" and "CAERN" in de(x) and "ADM" not in de(x))
    lav = soma(u, lambda x: x["Plano de contas"] == "Lavanderia")
    frutas = soma(u, lambda x: x["Plano de contas"] == "Encargos funcionários - alimentação")
    ps, as_, pu, au = EQ[u]
    hsab = (ps + as_) * 4 * F; hutil = (pu + au) * 8 * 52 * 5 / 12
    it = dict(energia=energia / horas * hs if energia else None, agua=agua / horas * hs if agua else None,
              lavanderia=lav / at_mes * at_sab, frutas=frutas * hsab / (hsab + hutil) / F)
    estim = 15 * hs
    medido = sum(v for v in it.values() if v)
    # sem conta de energia/água separada (Norte: dentro do condomínio do shopping), mantém a estimativa para essa parte
    out[nome] = dict(itens=it, base=dict(energia_mes=energia, agua_mes=agua, lav_mes=lav, frutas_mes=frutas, at_mes=at_mes, at_sab=at_sab, horas_mes=horas),
                     estimativa=estim, medido=medido)
    print(f"{nome:15} " + " | ".join(f"{k} {('R$ %.2f' % v) if v else '—'}" for k, v in it.items()) + f" | total medido R$ {medido:.2f} x estimativa R$ {estim:.0f}")
    print(f"{'':15} energia R$ {energia:.0f}/mês, água R$ {agua:.0f}/mês, lavanderia R$ {lav:.0f}/mês, frutas R$ {frutas:.0f}/mês, {at_mes:.0f} atend./mês, {at_sab:.1f}/sábado, {horas:.0f} h/mês")
json.dump(out, open("cp_sabado_4un.json", "w"), ensure_ascii=False, indent=1)
