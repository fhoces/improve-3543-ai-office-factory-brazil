"""Stack Overflow questions with an AI tag after the dump ends, to 31 December 2024, from the public Stack Exchange API.

The API needs no key for 300 requests a day; one page holds 100 questions. Run after 02_fetch_posts.py.
Output: inputs/posts/ai_questions_api.csv (date, tags). A check: the API's own count for 2022 against the dump's.
"""
import datetime, gzip, json, pathlib, sys, time, urllib.parse, urllib.request
import pandas as pd
from ai_tags import AI_TAGS
ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT / "inputs/posts"
def call(**k):
    q = dict(site="stackoverflow", tagged=";".join(AI_TAGS)) | k
    r = urllib.request.Request("https://api.stackexchange.com/2.3/search?" + urllib.parse.urlencode(q), headers={"Accept-Encoding": "gzip"})
    d = json.loads(gzip.decompress(urllib.request.urlopen(r, timeout=60).read()))
    time.sleep(max(d.get("backoff", 0), 0.3)); return d
ts = lambda s: int(datetime.datetime.fromisoformat(s + "T00:00:00+00:00").timestamp())
dump = pd.read_parquet(OUT / "ai_questions.parquet")
last = dump.date.max(); start = str(datetime.date.fromisoformat(last) + datetime.timedelta(1))
n22 = call(filter="total", fromdate=ts("2022-01-01"), todate=ts("2023-01-01"))["total"]
print("dump ends", last, "| questions of 2022: API", n22, "dump", int(dump.date.str[:4].eq("2022").sum()))
total = call(filter="total", fromdate=ts(start), todate=ts("2025-01-01"))["total"]; print("to fetch", total, flush=True)
if total > 27000: sys.exit("more than one day of the free quota")
rows, lo = {}, ts(start)
while True:                                   # windows of at most 20 pages, moving forward in time
    page, newest, more = 1, lo, True
    while more and page <= 20:
        d = call(pagesize=100, page=page, order="asc", sort="creation", fromdate=lo, todate=ts("2025-01-01"))
        for q in d["items"]:
            rows[q["question_id"]] = (datetime.datetime.fromtimestamp(q["creation_date"], datetime.timezone.utc).date().isoformat(), ";".join(q["tags"]))
            newest = max(newest, q["creation_date"])
        more = d["has_more"]; page += 1
    print(len(rows), "quota left", d["quota_remaining"], flush=True)
    if not more: break
    lo = newest
pd.DataFrame(rows.values(), columns=["date", "tags"]).to_csv(OUT / "ai_questions_api.csv", index=False)
open(ROOT / "inputs/SOURCES.tsv", "a").write(f"https://api.stackexchange.com/2.3/search ({start} to 2024-12-31)\tinputs/posts/ai_questions_api.csv\t\t\t{datetime.date.today()}\n")
print("done", len(rows), "expected", total)
