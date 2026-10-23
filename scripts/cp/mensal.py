"""Totais mensais (pelo mês de vencimento, só lançamentos pagos) dos grupos de custo que interessam ao sábado."""
import sys, re, collections, datetime as dt, json
sys.path.insert(0, sys.argv[1])
from ler_cp import ler
d = ler(sys.argv[2:])
def grupo(x):
    p, desc = x["Plano de contas"], x["Descrição do recebimento"].upper()
    if p == "Água/Energia":
        if "ADM" in desc: return "energia_agua_adm"
        if "BOSQUE" in desc: return "energia_bosque"
        if "CAERN" in desc: return "agua"
        return "energia"
    if p == "Materiais de copa e uso interno": return "uso_interno" if "USO INTERNO" in desc else "copa_outros"
    if p == "Compras Insumos": return "insumos_dois_a" if "DOIS A" in x["Entidade Nome"].upper() else "insumos_outros"
    if p == "Lavanderia" or "LAVANDERIA DE" in desc: return "lavanderia"
    if p == "Encargos funcionários - alimentação": return "alimentacao"
    if p == "Limpeza": return "limpeza"
    if p in ("Vale Transporte", "Encargos funcionários - vale transporte"): return "vt"
    if p in ("Salários", "Remuneração funcionários", "Adiantamento Salário", "Adiantamento Salários"): return "salarios"
    if p == "Bonificações": return "bonificacoes"
    if p == "Comissionamento": return "comissionamento"
    if p in ("Ajuda de Custos", "Funcionários - ajuda de custo"): return "ajuda_custo"
    return None
m = collections.defaultdict(lambda: collections.defaultdict(float)); n = collections.Counter()
for x in d:
    g = grupo(x)
    if not g or x["Situação"] != "Confirmado": continue
    v = x["Data do vencimento"]
    if not v: continue
    m[g][v.strftime("%Y-%m")] += x["Valor total"]; n[g] += 1
meses = [f"2025-{k:02d}" for k in range(10, 13)] + [f"2026-{k:02d}" for k in range(1, 10)]
print(f"{'grupo':18}" + "".join(f"{k[2:]:>8}" for k in meses) + f"{'média 12m':>11}{'média jan-set':>14}")
out = {}
for g in sorted(m):
    v = [m[g].get(k, 0.0) for k in meses]
    out[g] = dict(meses=dict(zip(meses, [round(a, 2) for a in v])), media12=round(sum(v) / 12, 2), media9=round(sum(v[3:]) / 9, 2))
    print(f"{g:18}" + "".join(f"{a:8.0f}" for a in v) + f"{sum(v) / 12:11.0f}{sum(v[3:]) / 9:14.0f}")
json.dump(out, open(sys.argv[1] + "/../cp_pet_mensal.json", "w"), ensure_ascii=False, indent=1)
