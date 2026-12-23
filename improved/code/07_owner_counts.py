"""Owners of AI software by year, to set beside Figure 2 of the paper, and the number of AI questions. Prints counts only, and writes
out/owner_counts.csv. Owners are counted by tax number (firms have 14 digits, persons a masked number) and by name."""
import pathlib, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]; I = ROOT / "inputs/inpi"
b = pd.read_csv(I / "PROG_COMP_DADOS_BASICOS.csv", dtype=str); b["year"] = pd.to_datetime(b.data_deposito, dayfirst=True).dt.year
t = pd.read_csv(I / "PROG_COMP_TIPO.csv", dtype=str)
a = b[b.year.between(1987, 2024) & b.codigo_interno.isin(t[t.codigo_tipo.str.startswith("IA", na=False)].codigo_interno)]
o = pd.read_csv(I / "PROG_COMP_TITULAR.csv", dtype=str).merge(a[["codigo_interno", "year"]], on="codigo_interno")
rows = []
for what, d, k in [("all owners, by tax number", o, "cnpj_cpf_titular"), ("all owners, by name", o, "nome_titular"),
                   ("firms only, by tax number", o[o.cnpj_cpf_titular.str.len() == 14], "cnpj_cpf_titular")]:
    n = {y: d[d.year <= y][k].nunique() for y in (2003, 2013, 2024)}
    rows.append((what, n[2003], n[2013], n[2024], round(100 * (n[2024] / n[2013] - 1))))
r = pd.DataFrame(rows, columns=["count", "2003", "2013", "2024", "growth_2013_2024_percent"]); r.to_csv(ROOT / "out/owner_counts.csv", index=False)
print(r.to_string(index=False))
P = ROOT / "inputs/posts"; d = pd.read_parquet(P / "ai_questions.parquet"); e = pd.read_csv(P / "ai_questions_api.csv")
print("AI questions to 2024:", len(d) + int((e.date > d.date.max()).sum()))
