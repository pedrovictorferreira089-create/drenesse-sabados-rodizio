"""Quem trabalha aos sábados (agenda do Belle) x folha de ponto de julho/2026; hora extra feita nos sábados."""
import collections, json, re, sys
import openpyxl
sys.path.insert(0, "/home/user/Claude")
from casar_nomes import melhor, toks

U = "/root/.claude/uploads/ca104f00-e00d-5894-a40b-0205b233a670/"
B = json.load(open("sab_prof.json"))
P = json.load(open("ponto_jul.json"))
SAB_JUL = ["2026-07-04", "2026-07-11", "2026-07-18", "2026-07-25"]
UN = ["Petrópolis", "Lagoa Nova", "Capim Macio", "Norte Shopping"]

def mins(s):
    s = (s or "").replace("*", "").strip()
    if not re.fullmatch(r"-?\d+:\d\d", s): return None
    n = s.startswith("-"); h, m = s.lstrip("-").split(":"); v = int(h) * 60 + int(m)
    return -v if n else v

# ---------- planilha de classificação: unidade, cargo e salário
wb = openpyxl.load_workbook(U + "6101d6ab-CLASSIFICA__O_POR_UNIDADE_E_FUN__O_1.xlsx", data_only=True)
cad = {}  # nome curto -> dict(unidade, cargo, salario, ajuda)
ws = wb["CLASSIFICAÇÃO"]
for r in range(7, 28):
    for col_n, col_c, un in ((2, 3, "Petrópolis"), (5, 6, "Lagoa Nova"), (8, 9, "Capim Macio"), (11, 12, "Norte Shopping")):
        n = ws.cell(r, col_n).value
        if isinstance(n, str) and n.strip():
            cad.setdefault(n.strip(), {}).update(unidade=un, cargo=ws.cell(r, col_c).value)
for r in range(31, 39):
    for col_n, col_c in ((2, 3), (5, 6), (8, 9), (11, 12)):
        n = ws.cell(r, col_n).value
        if isinstance(n, str) and n.strip():
            cad.setdefault(n.strip(), {}).update(unidade="Administrativo", cargo=ws.cell(r, col_c).value)
ws = wb["ESTETICA 1"]
grupo = None
for r in range(2, 85):
    a, b, c, d = (ws.cell(r, k).value for k in range(1, 5))
    if a in ("PETRÓPOLIS", "LAGOA NOVA", "CAPIM MACIO", "NORTE SHOPPING", "ADM"):
        grupo = {"PETRÓPOLIS": "Petrópolis", "LAGOA NOVA": "Lagoa Nova", "CAPIM MACIO": "Capim Macio", "NORTE SHOPPING": "Norte Shopping", "ADM": "Administrativo"}[a]
        continue
    if isinstance(a, str) and isinstance(c, (int, float)):
        x = cad.setdefault(a.strip(), {})
        x.setdefault("unidade", grupo); x.setdefault("cargo", b)
        x["salario"] = float(c)
        if d: x["ajuda"] = float(str(d).replace("R$", "").replace(".", "").replace(",", ".").strip()) if isinstance(d, str) else float(d)
SAL_CARGO = {"ESTAGIO": 1000, "JUNIOR": 1768, "PLENA": 1900, "TURBO": 1900, "AVANÇADO": 1900, "MASTER": 2200, "SENIOR": 3000, "RECEPÇÃO": 1700, "ASG": 1621}

# ---------- ponto: sábados de julho
pt = {}
for p in P:
    sab = {}
    for d in p["dias"]:
        if d["dia"] != "SAB": continue
        iso = "2026-" + d["data"][3:5] + "-" + d["data"][:2]
        e1, s1, e2, s2 = (mins(d.get(k)) for k in ("e1", "s1", "e2", "s2"))
        trab = (s1 - e1 if e1 is not None and s1 is not None else 0) + (s2 - e2 if e2 is not None and s2 is not None else 0)
        ent = d.get("e1") if e1 else None
        sai = d.get("s2") if s2 else (d.get("s1") if s1 else None)
        ocorr = re.sub(r"\*ESQUECEU DE REGISTRAR", "", d.get("obs") or "").strip(" ()") or ("" if trab else "sem registro")
        sab[iso] = dict(trab=trab, ent=ent, sai=sai, he1=mins(d.get("he1")) or 0, he2=mins(d.get("he2")) or 0, hnot=mins(d.get("hnot")) or 0,
                        saldo=mins(d.get("saldo")) or 0, ocorr=ocorr.replace("(", "").replace(")", ""), manual="*" in (d.get("e1") or "") + (d.get("s1") or "") + (d.get("s2") or ""))
    esc = p["escala"].get("SAB", [])
    pt[p["nome"]] = dict(cargo=p["cargo"], admissao=p["admissao"], escala_sab=" – ".join(x for x in esc if x != "--:--") or "sem sábado na escala", sab=sab)

# casamentos
belle_ponto = {b: melhor(b, list(pt)) for b in B if B[b]["dias"]}
ponto_belle = {v: k for k, v in belle_ponto.items() if v}
def achar_cad(nome):
    m = melhor(nome, list(cad), minimo=2)
    return m, cad.get(m, {})

pessoas = []
for nome, x in pt.items():
    b = ponto_belle.get(nome)
    cn, c = achar_cad(nome)
    un = None
    if b: un = max(B[b]["unidades"], key=B[b]["unidades"].get)
    un = un or c.get("unidade")
    sal = c.get("salario"); fonte = "planilha (salário-base)" if sal else None
    if not sal:
        cg = (c.get("cargo") or "").upper()
        if cg in SAL_CARGO: sal, fonte = SAL_CARGO[cg], f"pelo cargo ({cg.lower()})"
    estag = "ESTAG" in x["cargo"].upper() or "ESTAG" in (c.get("cargo") or "").upper()
    pessoas.append(dict(nome=nome, belle=b, cad=cn, unidade=un or "?", cargo_ponto=x["cargo"], cargo_cad=c.get("cargo"), salario=sal, fonte=fonte,
                        estagio=estag, escala=x["escala_sab"], sab=x["sab"], admissao=x["admissao"]))

json.dump(dict(pessoas=pessoas, belle_ponto=belle_ponto), open("equipe_sabado.json", "w"), ensure_ascii=False, indent=0, default=str)
tot = collections.Counter()
for p in sorted(pessoas, key=lambda p: (UN.index(p["unidade"]) if p["unidade"] in UN else 9, p["nome"])):
    he = sum(s["he1"] for s in p["sab"].values()); he2 = sum(s["he2"] for s in p["sab"].values())
    n = sum(1 for s in p["sab"].values() if s["trab"])
    tot[p["unidade"]] += he
    print(f'{p["unidade"][:10]:10} {p["nome"][:30]:30} cad={str(p["cad"])[:18]:18} sal={p["salario"]} ({p["fonte"]}) estag={p["estagio"]} sáb={n} HE={he//60}:{he%60:02d} HE2={he2}')
print(tot)
