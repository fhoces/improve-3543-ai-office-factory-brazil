"""The instrument (equations 7 and 8), the first stage (Table 1) and the effect on employment (Table 2 and others).

  python3 code/06_table2.py --scope "North region"
Reads out/exposure.parquet, out/baseline_language.parquet, inputs/posts/, and out/rais_cells.parquet when it exists.
Writes out/instrument.parquet, out/first_stage.csv and out/table2.csv. Every row names the employment files used (--scope), and the
column paper_weights says whether the printed number beside it uses equal weights (Table A18, panel A) or weights by software value.
"""
import argparse, pathlib, re
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]
# computing workers left out (families of CBO 2002), and military and police groups (first digit 0): paper, Section 3.2
IT = ("1236", "1425", "2122", "2123", "2124", "3171", "3172", "3133")
TAG = [(re.compile(p), t) for p, t in [(r"python-.*", "python"), (r"c\+\+\d\w", "c++"), (r"c#-\d.*", "c#"), (r"java-\d+", "java"),
      (r"php-\d.*|php\d", "php"), (r"delphi-.*", "delphi"), (r"vba|.*-vba", "vba"), (r"ruby-on-rails.*", "ruby"), (r"asp-classic", "asp-classic"),
      (r"oracle\w*-?.*", "oracle"), (r"sql-server.*|tsql", "sql-server"), (r"html5?", "html"), (r"css3?", "css"), (r"swift\d?", "swift"),
      (r"visual-foxpro|foxpro", "foxpro"), (r"common-lisp|lisp|clisp", "lisp"), (r"fortran.*", "fortran"), (r"gfortran", "fortran"), (r"excel.*", "excel"),
      (r"ms-access.*", "ms-access"), (r"x86|assembly|inline-assembly", "assembly"), (r"turbo-pascal|pascal|freepascal", "pascal"), (r"openedge|progress-4gl", "progress-4gl")]]
def tag_language(t):
    for p, l in TAG:
        if p.fullmatch(t): return l
    return t

def posts(folder, known):
    d = pd.read_parquet(folder / "ai_questions.parquet")
    api = folder / "ai_questions_api.csv"
    if api.exists():
        e = pd.read_csv(api); d = pd.concat([d, e[e.date > d.date.max()]])
    extra = folder / "mailing_list_posts.csv"     # optional: language,year,n (the Gmane part of the paper's measure)
    c = {}
    for date, tags in zip(d.date, d.tags):
        for l in {tag_language(t) for t in tags.split(";")} & known:
            c[(l, int(date[:4]))] = c.get((l, int(date[:4])), 0) + 1
    p = pd.DataFrame([(l, y, n) for (l, y), n in c.items()], columns=["language", "year", "n"])
    if extra.exists(): p = pd.concat([p, pd.read_csv(extra)]).groupby(["language", "year"], as_index=False).n.sum()
    return p, d

def demean(X, groups, tol=1e-10):
    X = X.copy()
    for _ in range(5000):
        old = X.copy()
        for g, w in groups:
            m = np.zeros((len(w), X.shape[1])); np.add.at(m, g, X); X -= (m / w[:, None])[g]
        if np.abs(X - old).max() < tol: return X
    raise SystemExit("fixed effects did not converge")

def reg(d, y, x, z, ctrl, fes, cluster="occ"):
    """2SLS (OLS when z is None) with absorbed fixed effects, single-observation groups dropped, clustered errors."""
    d = d.dropna(subset=[y, x] + ([z] if z else []) + ctrl)
    while True:
        keep = np.all([d.groupby(f)[y].transform("size") > 1 for f in fes], axis=0)
        if keep.all(): break
        d = d[keep]
    gs = []
    for f in fes:
        g = d.groupby(f, sort=False).ngroup().values; gs.append((g, np.bincount(g).astype(float)))
    M = demean(d[[y, x] + ([z] if z else []) + ctrl].values.astype(float), gs)
    Y, X = M[:, 0], np.column_stack([M[:, 1], M[:, 2 + bool(z):]])
    Z = np.column_stack([M[:, 2], M[:, 3:]]) if z else X
    P = Z @ np.linalg.solve(Z.T @ Z, Z.T @ X)
    A = np.linalg.inv(P.T @ X); b = A @ (P.T @ Y); u = Y - X @ b
    cl = d.groupby(cluster, sort=False).ngroup().values; G = cl.max() + 1; S = np.zeros((G, X.shape[1])); np.add.at(S, cl, P * u[:, None])
    n, k = len(Y), X.shape[1] + sum(len(w) for f, (g, w) in zip(fes, gs) if f != cluster)
    V = A @ (S.T @ S) @ A.T * G / (G - 1) * (n - 1) / (n - k)
    return dict(coef=b[0], se=V[0, 0] ** .5, n=n, occupations=G)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--scope", required=True); a.add_argument("--root", default=str(ROOT))
    a.add_argument("--stock", choices=["active", "any"], default="active", help="contracts open on 31 December, or all of the year")
    a.add_argument("--public", choices=["nature", "statutory"], default="nature", help="which workers count as government employees")
    a = a.parse_args(); root = pathlib.Path(a.root); out = root / "out"
    e = pd.read_parquet(out / "exposure.parquet"); base = pd.read_parquet(out / "baseline_language.parquet")
    p, allposts = posts(root / "inputs/posts", set(base.language))
    B = base.pivot(index="occ", columns="language", values="base")
    W = p.pivot_table(index="year", columns="language", values="n", aggfunc="sum").reindex(index=range(2003, 2025), columns=B.columns).fillna(0)
    s = W.sum(axis=1); share = W.div(s.where(s > 0), axis=0).fillna(0)       # years with no post in any language count as zero
    iv = (B @ share.T).T.cumsum().T.rename_axis(columns="year").stack().rename("iv").reset_index()
    d = iv.merge(e, on=["occ", "year"])
    d = d[~d.occ.str.startswith("0") & ~d.occ.str[:4].isin(IT)]
    d["g1y"] = d.occ.str[0] + "_" + d.year.astype(str); d["g2y"] = d.occ.str[:2] + "_" + d.year.astype(str)
    for c in ["ai", "nonai", "iv"]: d[c] = (d[c] - d[c].mean()) / d[c].std()
    d.to_parquet(out / "instrument.parquet", index=False)
    fs = []
    for col, fe, ctl in [(1, "year", []), (2, "g1y", []), (2, "g1y", ["nonai"]), (4, "g2y", [])]:
        fs.append(dict(column=col, extra_control=",".join(ctl) or "none", **reg(d, "ai", "iv", None, ctl, ["occ", fe])))
    f = pd.DataFrame(fs); f["paper"] = f.column.map({1: .402, 2: .390, 4: .386}); f["paper_n"] = 56568; f["paper_weights"] = "value"
    f.loc[f.extra_control != "none", ["paper", "paper_n", "paper_weights"]] = None   # Table 1 has no such column
    f.to_csv(out / "first_stage.csv", index=False); print(f.round(4).to_string())
    if not (out / "rais_cells.parquet").exists(): raise SystemExit("no employment files: Table 2 not run")
    r = pd.read_parquet(out / "rais_cells.parquet")
    r = r[(r["public" if a.public == "nature" else "statutory"] == 0) & ((r.active == 1) | (a.stock == "any"))]
    r = r.groupby(["occ", "year"], as_index=False)[["n", "age", "school", "tenure", "wage", "nwage"]].sum()
    r["log_emp"] = np.log(r.n)
    for v in ["age", "school", "tenure"]: r["log_" + v] = np.log((r[v] / r.n).where(r[v] > 0))
    r["log_wage"] = np.log((r.wage / r.nwage).where(r.nwage > 0))
    m = d.merge(r, on=["occ", "year"])
    lag = r[["occ", "year"] + [c for c in r if c.startswith("log_")]].assign(year=r.year + 1)
    m = m.merge(lag, on=["occ", "year"], how="left", suffixes=("", "_lag"))
    T = []
    def add(table, col, y, z, ctl, fe, paper, paper_n, weights="value"):
        T.append(dict(table=table, column=col, outcome=y, method="2SLS" if z else "OLS", **reg(m, y, "ai", z, ctl, ["occ", fe]), paper=paper, paper_n=paper_n, paper_weights=weights))
    full = lambda y: [y + "_lag", "nonai"]
    for c, (y, v) in enumerate([("log_emp", .0208), ("log_age", -.00344), ("log_school", -.00188), ("log_tenure", -.0140), ("log_wage", .00139)], 1):
        add("Table A18 A", c, y, "iv", full(y), "g1y", v, None, "equal")          # the table prints no number of observations
    add("Table 2 A", 1, "log_emp", "iv", full("log_emp"), "year", .0344, 50441)
    add("Table 2 A", 4, "log_emp", "iv", full("log_emp"), "g2y", .0190, 50364)
    add("Table 2 B", 1, "log_emp", None, full("log_emp"), "year", .00425, 50441)
    add("Table 2 B", 2, "log_emp", None, full("log_emp"), "g1y", .00256, 50441)
    add("Table A17 D (no controls)", 1, "log_emp", "iv", [], "g1y", .0448, None)
    T = pd.DataFrame(T); T.insert(0, "employment_files", a.scope); T.to_csv(out / "table2.csv", index=False)
    print(T.round(5).to_string())
