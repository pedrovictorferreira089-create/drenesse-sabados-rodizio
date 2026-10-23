"""Lê as exportações de contas a pagar (uma ou mais planilhas) e devolve uma lista de dicionários limpos."""
import datetime as dt
import openpyxl

NUM = ("Valor", "Desconto", "Juros", "Taxa do banco", "Taxa da operadora", "Valor total")
DAT = ("Data do vencimento", "Data de competência", "Data de confirmação")


def num(v):
    if v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    s = str(v).strip()
    if "," in s: s = s.replace(".", "").replace(",", ".")
    return float(s) if s else 0.0


def data(v):
    if v is None or str(v).strip() == "": return None
    if isinstance(v, dt.datetime): return v.date()
    if isinstance(v, dt.date): return v
    try: return dt.datetime.strptime(str(v).strip()[:10], "%d/%m/%Y").date()
    except ValueError: return None


def ler(arquivos):
    out = []
    for f in arquivos:
        ws = openpyxl.load_workbook(f, read_only=True, data_only=True).worksheets[0]
        rows = ws.iter_rows(values_only=True)
        cab = [str(c).strip() for c in next(rows)]
        for i, r in enumerate(rows, start=2):
            if not any(v is not None and str(v).strip() for v in r): continue
            x = dict(zip(cab, r))
            for c in NUM: x[c] = num(x.get(c))
            for c in DAT: x[c] = data(x.get(c))
            for c in cab:
                if c not in NUM and c not in DAT: x[c] = "" if x.get(c) is None else str(x[c]).strip()
            x["arquivo"] = f.split("/")[-1]; x["linha"] = i
            out.append(x)
    return out
