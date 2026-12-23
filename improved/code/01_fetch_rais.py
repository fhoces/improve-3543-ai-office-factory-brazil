"""Download the public RAIS worker files (Ministry of Labor, no sign-in) for the regions and years asked for.

  python3 code/01_fetch_rais.py --region NORTE --years 2003-2024 --max-gb 2.5
  python3 code/01_fetch_rais.py --region ALL   --years 2003-2024 --max-gb 45     (the whole country, about 43 GB)

2003 to 2017: one file per state. 2018 on: one file per block of states. Files go to inputs/rais/<year>/. The script
refuses to start when the files asked for add up to more than --max-gb. Every file gets a line in inputs/SOURCES.tsv.
"""
import argparse, concurrent.futures as cf, datetime, hashlib, pathlib, re, subprocess, sys
BASE = "ftp://ftp.mtps.gov.br/pdet/microdados/RAIS"
ROOT = pathlib.Path(__file__).resolve().parents[1]
UF = {"NORTE": "AC AM AP PA RO RR TO", "NORDESTE": "AL BA CE MA PB PE PI RN SE", "CENTRO_OESTE": "DF GO MS MT",
      "SUL": "PR RS SC", "MG_ES_RJ": "MG ES RJ", "SP": "SP"}

def listing(year):
    r = subprocess.run(["curl", "-s", "--max-time", "60", "--retry", "3", f"{BASE}/{year}/"], capture_output=True)
    out = []
    for ln in r.stdout.decode("latin-1").splitlines():
        m = re.match(r"\S+\s+\S+\s+(\d+)\s+(.+\.7z)\s*$", ln.strip(), re.I)
        if m and "estab" not in m[2].lower() and "estb" not in m[2].lower():
            out.append((m[2], int(m[1])))
    return out

def wanted(name, regions):
    if name.upper().startswith("RAIS_VINC"):
        return regions == "ALL" or any(name.upper() == f"RAIS_VINC_PUB_{r}.7Z" for r in regions.split(","))
    return regions == "ALL" or any(name[:2].upper() in UF[r].split() for r in regions.split(","))

def get(job):
    year, name, size = job
    p = ROOT / "inputs/rais" / str(year) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(6):
        if p.exists() and p.stat().st_size == size:
            break
        subprocess.run(["curl", "-s", "-C", "-", "--speed-limit", "1000", "--speed-time", "60", "-o", str(p),
                        f"{BASE}/{year}/{name}"])
    ok = p.exists() and p.stat().st_size == size
    h = hashlib.file_digest(open(p, "rb"), "sha256").hexdigest() if ok else "INCOMPLETE"
    return f"{BASE}/{year}/{name}\tinputs/rais/{year}/{name}\t{size}\t{h}\t{datetime.date.today()}"

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--region", required=True); a.add_argument("--years", required=True)
    a.add_argument("--max-gb", type=float, default=2.5)
    a = a.parse_args()
    lo, hi = map(int, a.years.split("-"))
    jobs = [(y, n, s) for y in range(lo, hi + 1) for n, s in listing(y) if wanted(n, a.region)]
    gb = sum(j[2] for j in jobs) / 1e9
    print(f"{len(jobs)} files, {gb:.2f} GB", flush=True)
    if gb > a.max_gb:
        sys.exit("more than --max-gb: nothing downloaded")
    with cf.ThreadPoolExecutor(4) as ex, open(ROOT / "inputs/SOURCES.tsv", "a") as f:
        for line in ex.map(get, jobs):
            f.write(line + "\n"); f.flush()
            if "INCOMPLETE" in line: print("INCOMPLETE", line, flush=True)
    print("done", flush=True)
