# Improvement of "Artificial intelligence in the office and the factory: Evidence from administrative software registry data" (de Souza)

Federal Reserve Bank of Chicago Working Paper 2025-11, revision of June 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
paper by the census project, that goes from public records of Brazil to the effect of AI software on employment. **It ran on one region
only, 7 of the 27 states, so it is not a test of the paper's number, which has not been computed.** An early step computed for the whole
country misses: 0.445 against 0.390. In the region the effect has the other sign with the paper's main controls. Every software registration
counts the same here, as in one of the paper's own variants (Table A18, panel A). The paper's main version weights them by a value
estimated from share prices. That step is not in this repository: section 3 of the report describes it and says why. Everything is in
`improved/`. It holds none of the author's materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.21033/wp-2025-11. The author published no code and no data for it. Section 2 of the report lists the
  places searched.
- **Software registry** (INPI open data): https://dadosabertos.inpi.gov.br/index/programas_de_computador/.
- **Task lists of occupations** (Ministry of Labor): https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads.
- **Employment records, RAIS** (Ministry of Labor): ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/, about 43 GB for the whole country.
- **Stack Overflow questions**: https://huggingface.co/datasets/mikex86/stackoverflow-posts, a public copy of the data dump, and
  https://api.stackexchange.com for the later months.

Section 7 of the report gives the terms of each source. `improved/inputs/SOURCES.tsv` gives the address, size and checksum of each file used.

## Running

Python 3.11 and the programs curl and bsdtar. The commands, in order, are in [improved/README.md](improved/README.md). The test needs no
download. From `improved/`:

    python3 test/run_test.py      # made-up files, under a minute

With the files in place, the steps after the downloads take about five minutes for the North region.
