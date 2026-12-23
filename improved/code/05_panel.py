"""Occupation by year sums from the RAIS worker files, read as a stream out of the .7z archives (nothing is unpacked).

Output: out/rais_cells.parquet, one row per year, occupation, public-employer flag and active flag, with the number of
contracts and the sums of age, schooling, tenure and wage. 06_table2.py applies the sample rules to these cells, so that a
rule can change without reading the files again. Files already in out/cells/ are not read again. Three files at a time.
A column is found by its name without accents; the script stops when a file lacks one.
"""
import concurrent.futures as cf, pathlib, re, subprocess, sys, unicodedata
import pandas as pd
ROOT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
CELLS = ROOT / "out/cells"
# name in this script: patterns for the header, 2003 to 2017 files first, then the names used later
COLS = {"occ": r"cbo ocupacao 2002|cbo 2002 ocupacao.*|cbo2002.*ocupacao.*|cbo ocupacao.*", "active": r"vinculo ativo 31/12.*|ind vinculo ativo 31/12.*",
        "educ": r"escolaridade apos 2005.*|grau instrucao 2005-1985.*", "age": r"idade.*", "tenure": r"tempo emprego.*",
        "wage": r"vl remun media nom.*|vl rem media nom.*", "nature": r"natureza juridica.*", "link": r"tipo vinculo.*"}
# years of schooling for the eleven codes of the schooling variable (our mapping, see choices.tsv)
SCHOOL = {1: 0, 2: 3, 3: 5, 4: 7, 5: 9, 6: 10.5, 7: 12, 8: 14, 9: 16, 10: 18, 11: 22}

def plain(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower().strip().strip('"')) if not unicodedata.combining(c))

def one(path):
    year = int(path.parent.name); target = CELLS / f"{year}_{path.stem}.parquet"
    if target.exists(): return f"{target.name} kept"
    p = subprocess.Popen(["bsdtar", "-xOf", str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    head = p.stdout.readline().decode("latin-1").rstrip("\r\n")
    sep = ";" if head.count(";") > head.count(",") else ","
    names = [plain(x) for x in head.split(sep)]; pos = {}
    for k, pat in COLS.items():
        for alt in pat.split("|"):
            hit = [i for i, n in enumerate(names) if re.fullmatch(alt, n) and "faixa" not in n]
            if hit: pos[k] = hit[0]; break
        else: p.kill(); raise SystemExit(f"{path}: no column for {k}: {names}")
    parts, nread = [], 0
    inv = {i: k for k, i in pos.items()}
    for d in pd.read_csv(p.stdout, sep=sep, header=None, usecols=sorted(inv), dtype=str, encoding="latin-1", chunksize=400_000, quotechar='"', on_bad_lines="error"):
        d = d.rename(columns=inv); nread += len(d)
        num = lambda c: pd.to_numeric(d[c].str.strip().str.replace(",", ".", regex=False), errors="coerce")
        o = d.occ.str.strip()
        g = pd.DataFrame({"occ": o.where(o.str.fullmatch(r"\d{5,6}").fillna(False), "").str.zfill(6).where(o.str.fullmatch(r"\d{5,6}").fillna(False), "unknown"),
            "active": num("active").fillna(0).astype(int), "public": d.nature.str.strip().str.startswith("1").fillna(False).astype(int),
            "statutory": d.link.str.strip().isin(["30", "31", "35"]).astype(int), "n": 1,
            "age": num("age"), "school": num("educ").map(SCHOOL), "tenure": num("tenure"), "wage": num("wage")})
        g["nwage"] = (g.wage > 0).astype(int)
        parts.append(g.groupby(["occ", "active", "public", "statutory"], as_index=False).sum())
    if p.wait() != 0: raise SystemExit(f"{path}: the archive did not read to its end")
    r = pd.concat(parts).groupby(["occ", "active", "public", "statutory"], as_index=False).sum()
    r.insert(0, "year", year); r.insert(0, "file", path.stem); r.to_parquet(target, index=False)
    return f"{target.name} {nread} contracts, {int(r.n[r.active == 1].sum())} active, unknown occupation {int(r.n[r.occ == 'unknown'].sum())}"

if __name__ == "__main__":
    CELLS.mkdir(parents=True, exist_ok=True)
    files = sorted(ROOT.glob("inputs/rais/*/*.7z"))
    with cf.ProcessPoolExecutor(3) as ex:
        for msg in ex.map(one, files): print(msg, flush=True)
    c = pd.concat([pd.read_parquet(f) for f in sorted(CELLS.glob("*.parquet"))])
    c.groupby(["year", "occ", "active", "public", "statutory"], as_index=False).sum(numeric_only=True).to_parquet(ROOT / "out/rais_cells.parquet", index=False)
    print("done", len(files), "files")
