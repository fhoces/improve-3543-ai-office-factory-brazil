"""Stack Overflow questions with an AI tag, by creation date, from a public copy of the Stack Exchange data dump.

Source: huggingface.co/datasets/mikex86/stackoverflow-posts (59 parquet files, 34 GB). Only three columns are read over
the network (CreationDate, Tags, PostTypeId), about 0.6 GB in all. Output:
  inputs/posts/ai_questions.parquet    one row per question with at least one AI tag: date, tags
  inputs/posts/tag_year_all.csv        all questions by tag and year (used only to see which tags exist)
  inputs/posts/dump_last_month.csv     questions per month in the dump, to see where it ends
"""
import collections, datetime, json, pathlib, time, urllib.request
import fsspec, pandas as pd, pyarrow.parquet as pq
from ai_tags import AI_TAGS
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "inputs/posts"; OUT.mkdir(parents=True, exist_ok=True)
REPO = "mikex86/stackoverflow-posts"; REV = "9e791fe8997879cf127e2a0b006bad3484bbda32"
ai = set(AI_TAGS)
files = sorted(x["path"] for x in json.load(urllib.request.urlopen(
    f"https://huggingface.co/api/datasets/{REPO}/tree/{REV}?recursive=true")) if x["path"].endswith(".parquet"))
fs = fsspec.filesystem("https")
rows, tagyear, months, nbytes = [], collections.Counter(), collections.Counter(), 0
for k, name in enumerate(files):
    for attempt in range(5):
        try:
            pf = pq.ParquetFile(fs.open(f"https://huggingface.co/datasets/{REPO}/resolve/{REV}/{name}", block_size=2**20))
            t = pf.read(columns=["CreationDate", "Tags", "PostTypeId"]).to_pandas()
            break
        except Exception as e:
            print("again", name, repr(e)[:200], flush=True); time.sleep(20)
    else:
        raise SystemExit("failed: " + name)
    t = t[t.PostTypeId == 1]
    months.update(t.CreationDate.astype(str).str[:7])
    for d, tags in zip(t.CreationDate.astype(str), t.Tags):
        tags = [] if tags is None else list(tags)
        for g in tags: tagyear[(g, d[:4])] += 1
        if ai.intersection(tags): rows.append((d[:10], ";".join(tags)))
    print(k, name, len(t), len(rows), flush=True)
pd.DataFrame(rows, columns=["date", "tags"]).to_parquet(OUT / "ai_questions.parquet")
pd.DataFrame([(g, y, n) for (g, y), n in tagyear.items()], columns=["tag", "year", "n"]).to_csv(OUT / "tag_year_all.csv", index=False)
pd.DataFrame(sorted(months.items()), columns=["month", "questions"]).to_csv(OUT / "dump_last_month.csv", index=False)
with open(ROOT / "inputs/SOURCES.tsv", "a") as f:
    f.write(f"https://huggingface.co/datasets/{REPO} revision {REV}, columns CreationDate, Tags, PostTypeId\tinputs/posts/\t\t\t{datetime.date.today()}\n")
