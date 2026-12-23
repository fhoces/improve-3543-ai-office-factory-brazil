# AI in the office and the factory: code from the paper, on public data

Code written from the working paper of Gustavo de Souza, "Artificial intelligence in the office and the factory: Evidence
from administrative software registry data" (Federal Reserve Bank of Chicago Working Paper 2025-11, revision of June 2026).
The author published no code and no data. This code is not the author's. See [the report](../IMPROVEMENT-REPORT.md) for what was checked.

It ran on one region only, 7 of the 27 states of Brazil. The paper's number for the whole country has not been computed. Every software
registration counts the same, as in the paper's Table A18, panel A. The paper's main version weights them by a value estimated from share
prices, a step that is not here (see section 3 of the report).

## Steps
Run from this folder, with Python 3.11 (pandas, numpy, scipy, scikit-learn, threadpoolctl, pyarrow, fsspec, aiohttp, statsmodels
for the test) and the programs curl and bsdtar.

| Script | What it does | Paper |
|---|---|---|
| code/01_fetch_rais.py | Downloads the public employment records (RAIS) for the regions asked for | Section 3.2 |
| code/02_fetch_posts.py, 02b_fetch_posts_api.py | Stack Overflow questions with an AI tag, by date | Appendix C.3 |
| code/03_exposure.py | Text model and exposure of each occupation to AI software; baseline by programming language | Sections 5.1 and 5.3, Appendix C.1 |
| code/05_panel.py | Workers by occupation and year | Section 3.2 |
| code/06_table2.py | Instrument, first stage, effect on employment | Sections 5.2 and 5.3, Tables 1, 2 and A18 |
| code/07_owner_counts.py | Owners of AI software by year | Figure 2 |
| test/run_test.py | Runs steps 03, 05 and 06 on small made-up files; writes only passed or failed | |

```
# first put the registry and the task lists in place by hand (no script): see "Inputs" below
python3 code/02_fetch_posts.py && python3 code/02b_fetch_posts_api.py
python3 code/03_exposure.py
python3 code/01_fetch_rais.py --region NORTE --years 2003-2024 --max-gb 2.5
python3 code/05_panel.py
python3 code/06_table2.py --scope "North region (7 of 27 states)"
python3 code/07_owner_counts.py
python3 test/run_test.py
```

There is no step 04. For the whole country: `--region ALL --max-gb 45` in step 01 (about 43 GB), then steps 05 and 06.
The number to compare is then the one of Table A18, panel A, 0.0208, and not the main 0.0217.

## Inputs, all public
- inputs/inpi/: the seven tables of programas_de_computador.zip, https://dadosabertos.inpi.gov.br/index/programas_de_computador/
- inputs/cbo/: cbo2002-perfilocupacional.csv, https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads
- inputs/rais/, inputs/posts/: made by the scripts. inputs/SOURCES.tsv lists every address, size, date and sha256.
- Optional: inputs/posts/mailing_list_posts.csv (language, year, n) adds the mailing lists of the paper, which it does not name.

No data file is distributed with the code.

## Switches
`03_exposure.py --values` (equal, the default, or a CSV of your own weights with the columns codigo_interno and value), `--baseline` (ai or all), `--k` (300); `06_table2.py --stock` (active or any),
`--public` (nature or statutory). Every choice the paper leaves open is in out/choices.tsv.
