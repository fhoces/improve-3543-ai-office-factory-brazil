"""MADE UP, FOR EXECUTION ONLY. Small invented registry, task, post and worker files, with a planted effect of exposure on
employment. Runs 03, 05 and 06 on them and writes only "passed" or "failed" to test/RESULT.txt."""
import pathlib, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; CODE = HERE.parent / "code"; sys.path.insert(0, str(CODE))
import importlib; T2 = importlib.import_module("06_table2")
rng = np.random.default_rng(3543); R = pathlib.Path(tempfile.mkdtemp()); res = []
def check(name, ok): res.append((name, "passed" if ok else "failed"))
def run(*c):
    r = subprocess.run([sys.executable, *map(str, c)], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:])
    return r.returncode == 0
words = np.array([f"palavra{i}" for i in range(400)]); langs = ["DELPHI", "JAVA", "PYTHON", "C", "PHP"]
for d in ("inputs/inpi", "inputs/cbo", "inputs/posts", "out"): (R / d).mkdir(parents=True)
topic = lambda k, n: rng.choice(words[k * 80:(k + 1) * 80], n)
N = 3000; yr = rng.integers(1995, 2025, N); lk = rng.integers(0, 5, N); ai = rng.random(N) < .3; ids = [str(i) for i in range(N)]
b = pd.DataFrame({"codigo_interno": ids, "numero_inpi": ids, "data_deposito": [f"05/06/{y}" for y in yr], "titulo_programa": [" ".join(topic(k, 8)) for k in lk]})
b.to_csv(R / "inputs/inpi/PROG_COMP_DADOS_BASICOS.csv", index=False)
pd.DataFrame({"codigo_interno": ids, "codigo_tipo": np.where(ai, "IA-01", "AP-01"), "descricao_tipo": np.where(ai, "inteligencia", "aplicativo")}).to_csv(R / "inputs/inpi/PROG_COMP_TIPO.csv", index=False)
pd.DataFrame({"codigo_interno": ids, "codigo_campo": "AD-01", "descricao_campo": "campo"}).to_csv(R / "inputs/inpi/PROG_COMP_CAMPOS.csv", index=False)
pd.DataFrame({"codigo_interno": ids, "linguagem": [langs[k] for k in lk]}).to_csv(R / "inputs/inpi/PROG_COMP_LINGUAGEM.csv", index=False)
occ = [f"{1 + i % 4}1{i // 4:02d}05" for i in range(160)]; L = ["COD_GRANDE_GRUPO;COD_SUBGRUPO_PRINCIPAL;COD_SUBGRUPO;COD_FAMILIA;COD_OCUPACAO;SGL_GRANDE_AREA;NOME_GRANDE_AREA;COD_ATIVIDADE;NOME_ATIVIDADE"]
for o in occ:
    mix = rng.dirichlet(np.ones(5) * .4)
    for j in range(20): L.append(f"1;11;111;1111;{o};A;AREA;{j};" + " ".join(topic(rng.choice(5, p=mix), 6)))
(R / "inputs/cbo/t.csv").write_text("\n".join(L), encoding="latin1")
q = [(f"{y}-03-01", f"{t};machine-learning") for y in range(2008, 2025) for k, t in enumerate(["delphi", "java", "python", "c", "php"]) for _ in range(int(20 + 30 * (y - 2007) * [.1, .6, 2, .3, .8][k] * rng.uniform(.5, 1.5)))]
pd.DataFrame(q, columns=["date", "tags"]).to_parquet(R / "inputs/posts/ai_questions.parquet")
check("03_exposure runs", run(CODE / "03_exposure.py", "--inpi", R / "inputs/inpi", "--cbo", R / "inputs/cbo/t.csv", "--out", R / "out", "--k", 100))
pd.DataFrame({"codigo_interno": ids, "value": 2.0}).to_csv(R / "weights.csv", index=False)
run(CODE / "03_exposure.py", "--inpi", R / "inputs/inpi", "--cbo", R / "inputs/cbo/t.csv", "--out", R / "w2", "--k", 100, "--values", R / "weights.csv")
x1, x2 = (pd.read_parquet(R / f / "exposure.parquet") for f in ("out", "w2"))
check("no weights file means equal weights", bool(np.allclose(x2[["ai", "nonai"]], 2 * x1[["ai", "nonai"]])))
e = pd.read_parquet(R / "out/exposure.parquet"); e = e[e.year >= 2003].copy(); BETA = .3
e["x"] = (e.ai - e.ai.mean()) / e.ai.std(); fe = dict(zip(occ, rng.normal(5, .2, len(occ))))
e["target"] = np.exp(e.occ.map(fe) + BETA * e.x + rng.normal(0, .02, len(e))).round().astype(int)
head = "CBO Ocupação 2002;Vínculo Ativo 31/12;Faixa Etária;Escolaridade após 2005;Idade;Natureza Jurídica;Vl Remun Média Nom;Tempo Emprego;Tipo Vínculo"
for y, g in e.groupby("year"):
    p = R / f"inputs/rais/{y}"; p.mkdir(parents=True)
    ln = [f"{o};1;04;{rng.integers(1, 10):02d};{rng.integers(18, 65)};2062;{rng.uniform(600, 4000):010.2f};{rng.uniform(0, 90):6.1f};10".replace(".", ",") for o, n in zip(g.occ, g.target) for _ in range(n)]
    ln += [f"{occ[0]};0;04;07;30;2062;0000000900,00;   12,5;10"] * 7 + [f"{occ[0]};1;04;07;30;1015;0000000900,00;   12,5;30"] * 9
    (p / "AC.txt").write_text(head + "\n" + "\n".join(ln) + "\n", encoding="latin-1")
    subprocess.run(["bsdtar", "-a", "-cf", str(p / "AC.7z"), "-C", str(p), "AC.txt"], check=True); (p / "AC.txt").unlink()
check("05_panel runs", run(CODE / "05_panel.py", R))
c = pd.read_parquet(R / "out/rais_cells.parquet"); k = c[(c.active == 1) & (c.public == 0)].groupby(["occ", "year"]).n.sum()
check("cell counts equal the made-up workers", bool((k.sort_index() == e.set_index(["occ", "year"]).target.sort_index()).all()))
check("closed contracts and public employers are kept apart", c[c.active == 0].n.sum() == 7 * 22 and c[c.public == 1].n.sum() == 9 * 22)
check("06_table2 runs", run(CODE / "06_table2.py", "--scope", "MADE UP", "--root", R))
t = pd.read_csv(R / "out/table2.csv"); r = t[t.table.str.startswith("Table A17")].iloc[0]
check("the planted effect is inside the 95 percent interval", abs(r.coef - BETA) < 1.96 * r.se + .02)
# the regression routine against a plain regression with dummy variables
import statsmodels.api as sm
d = pd.DataFrame({"occ": np.repeat([f"{i:02d}" for i in range(30)], 8), "year": np.tile(range(8), 30)}); d["z"] = rng.normal(size=240); d["w"] = rng.normal(size=240)
d["x"] = .5 * d.z + rng.normal(size=240); d["y"] = .4 * d.x + .2 * d.w + rng.normal(size=240)
D = pd.concat([pd.get_dummies(d.occ, dtype=float), pd.get_dummies(d.year, dtype=float).iloc[:, 1:]], axis=1); Xm = np.column_stack([d.x, d.w, D]); Zm = np.column_stack([d.z, d.w, D])
iv = np.linalg.solve(Zm.T @ Xm, Zm.T @ d.y)[0]; ols = sm.OLS(d.y, Xm).fit(cov_type="cluster", cov_kwds={"groups": d.occ.astype(int).values})
a, o = T2.reg(d, "y", "x", "z", ["w"], ["occ", "year"]), T2.reg(d, "y", "x", None, ["w"], ["occ", "year"])
check("2SLS equals the dummy-variable formula", abs(a["coef"] - iv) < 1e-8); check("OLS equals statsmodels", abs(o["coef"] - ols.params.iloc[0]) < 1e-8)
n, kk = 240, 2 + 8; adj = (n - Xm.shape[1]) / (n - kk)
check("clustered error equals statsmodels up to the count of nested effects", abs(o["se"] ** 2 / (ols.bse.iloc[0] ** 2 * adj) - 1) < 1e-6)
(HERE / "RESULT.txt").write_text("Made-up files, for execution only. No number from them is reported.\n" + "\n".join(f"{b}: {a}" for a, b in res) + "\n")
print((HERE / "RESULT.txt").read_text()); shutil.rmtree(R)
