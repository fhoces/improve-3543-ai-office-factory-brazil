"""Exposure of each occupation to AI software, to other software, and the baseline exposure by programming language.

Paper: Section 5.1 and Appendix C.1. Inputs: the open registry tables of INPI (inputs/inpi) and the task lists of the
Ministry of Labor (inputs/cbo). Outputs in out/:
  exposure.parquet        occupation, year: ai, nonai (sums of similarity times weight over software deposited by the year)
  baseline_language.parquet  language, occupation: average similarity with software in that language deposited before 2003
  registry_checks.csv     counts to compare with the paper

Switches: --values equal (the default: every registration counts the same, as in Table A18, panel A) | a CSV of the reader's own weights
(columns codigo_interno,value; none comes with this code); --baseline ai | all (software counted before 2003).
"""
import argparse, pathlib, re, unicodedata
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from threadpoolctl import threadpool_limits
from languages import language
ROOT = pathlib.Path(__file__).resolve().parents[1]
YEARS = range(2002, 2025)

def norm(s):
    s = unicodedata.normalize("NFKD", str(s).lower())
    return "".join(c for c in s if not unicodedata.combining(c))

def registry(folder):
    rd = lambda n: pd.read_csv(folder / n, dtype=str).drop_duplicates()
    b = rd("PROG_COMP_DADOS_BASICOS.csv")
    b["year"] = pd.to_datetime(b.data_deposito, dayfirst=True).dt.year
    b = b[b.year.between(1987, 2024)]
    t, c, l = rd("PROG_COMP_TIPO.csv"), rd("PROG_COMP_CAMPOS.csv"), rd("PROG_COMP_LINGUAGEM.csv")
    j = lambda d, k: d.dropna(subset=[k]).drop_duplicates(["codigo_interno", k]).groupby("codigo_interno")[k].agg(" ".join)
    b["fields"], b["types"] = b.codigo_interno.map(j(c, "descricao_campo")), b.codigo_interno.map(j(t, "descricao_tipo"))
    b["ai"] = b.codigo_interno.isin(t[t.codigo_tipo.str.startswith("IA", na=False)].codigo_interno)
    b["doc"] = (b.titulo_programa.fillna("") + " " + b.fields.fillna("") + " " + b.types.fillna("")).map(norm)
    l["language"] = l.linguagem.map(lambda x: re.sub(r"\s+", " ", norm(x)).strip().upper())
    l["language"] = l.language.map(language)
    return b.reset_index(drop=True), l.dropna(subset=["language"])[["codigo_interno", "language"]].drop_duplicates()

def tasks(path):
    # a few task texts hold semicolons, so each line is cut at the first eight only
    lines = open(path, encoding="latin1").read().splitlines()
    p = pd.DataFrame([x.split(";", 8) for x in lines[1:] if x.count(";") >= 8], columns=lines[0].split(";"))
    p = p[p.NOME_ATIVIDADE.str.strip() != ""]
    p["task"] = p.NOME_ATIVIDADE.map(norm).str.strip()
    return p.rename(columns={"COD_OCUPACAO": "occ"})[["occ", "task"]]

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--values", default="equal"); a.add_argument("--baseline", choices=["ai", "all"], default="ai")
    a.add_argument("--inpi", default=str(ROOT / "inputs/inpi")); a.add_argument("--cbo", default=str(ROOT / "inputs/cbo/cbo2002-perfilocupacional.csv"))
    a.add_argument("--out", default=str(ROOT / "out")); a.add_argument("--k", type=int, default=300)
    a = a.parse_args(); out = pathlib.Path(a.out); out.mkdir(exist_ok=True)
    b, lang = registry(pathlib.Path(a.inpi)); p = tasks(a.cbo)
    occ = p.drop_duplicates().groupby("occ").task.agg(" ".join)
    n = len(b)
    # dummies for words, idf = log((K+1)/(d+1)) + 1, rows scaled to length one: the formulas of Appendix C.1
    v = TfidfVectorizer(binary=True, max_df=0.8, smooth_idf=True, norm="l2", sublinear_tf=False)
    F = v.fit_transform(list(b.doc) + list(occ))
    # F is documents by words here, so the similarity of eq. (21) is the product of the rows of U_k S_k
    with threadpool_limits(4):                # 30 passes: the sums below then agree with a longer run to four digits
        Z = TruncatedSVD(min(a.k, min(F.shape) - 1), n_iter=30, random_state=0).fit_transform(F)
    S, O = Z[:n], Z[n:]
    b["v"] = 1.0
    if a.values != "equal":
        val = pd.read_csv(a.values, dtype={"codigo_interno": str}).set_index("codigo_interno").value
        b["v"] = b.codigo_interno.map(val); assert b.v.notna().all(), "a registration has no value"
    res = []
    for y in YEARS:
        m = b.year <= y
        g = lambda k: O @ (S[k.values] * b.v[k].values[:, None]).sum(0)
        res.append(pd.DataFrame({"occ": occ.index, "year": y, "ai": g(m & b.ai), "nonai": g(m & ~b.ai)}))
    pd.concat(res).to_parquet(out / "exposure.parquet", index=False)
    pre = b[(b.year < 2003) & (b.ai | (a.baseline == "all"))]
    pos = pd.Series(pre.index, index=pre.codigo_interno)
    L = lang[lang.codigo_interno.isin(pos.index)]
    rows = []
    for l, ids in L.groupby("language").codigo_interno:
        ix = pos[ids].values
        rows.append(pd.DataFrame({"language": l, "occ": occ.index, "base": O @ (S[ix] * b.v[ix].values[:, None]).mean(0)}))
    pd.concat(rows).to_parquet(out / "baseline_language.parquet", index=False)
    pd.DataFrame([("registrations deposited 1987 to 2024", n, 47427), ("of them with an AI class", int(b.ai.sum()), None),
        ("occupations with tasks", len(occ), 2641), ("unique tasks", p.task.nunique(), 49660),
        ("mean number of tasks of an occupation", round(p.groupby("occ").size().mean(), 1), 64),
        ("languages in software deposited before 2003", L.language.nunique(), None),
        ("words kept", F.shape[1], None)], columns=["what", "here", "paper"]).to_csv(out / "registry_checks.csv", index=False)
    print(open(out / "registry_checks.csv").read())
