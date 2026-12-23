# Improvement report: AI in the office and the factory (Brazil)

**Read this first.** The code ran on one region of Brazil only, 7 of the 27 states. This is not a test of the paper's number,
0.0217, which is for the whole country and has not been computed here. An early step that was computed for the whole country already
misses: the first stage is 0.445 against 0.390 in the paper. In the region the effect on employment has the other sign with the paper's
main controls, -0.684 (standard error 0.312), against 0.0208 in the paper's own variant with equal weights (Table A18, panel A).

**One step of the paper is not in this repository.** The paper weights each software registration by a value estimated from share prices.
Here every registration counts the same. Section 3 says why. The paper prints no first stage with equal weights, so the 0.390 (Table 1)
is a number with value weights.

| | |
|---|---|
| Study | Artificial intelligence in the office and the factory: Evidence from administrative software registry data |
| Authors | Gustavo de Souza, 2025 |
| Version used | Federal Reserve Bank of Chicago Working Paper 2025-11, revision of June 2026, https://doi.org/10.21033/wp-2025-11 |
| Census score before | 3 of 7: the method is described in detail, no code or data published |
| Census score after | 4 of 7: code now exists and runs on real public files, for one region of the country; mark "our code" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 9.06 dollars at API list prices: 4.98 for the searches, the code and its checks and 4.08 for the second check and this repository |

## 1. Summary
The paper publishes no code, no data and no address for its data. This repository adds code written from the paper for the steps
behind its main number, and shows that the main sources are open to anyone. The new score means that an outsider can run the steps.
It does not mean that the main number was reached: that needs about 43 GB of employment files, before which the census project stopped,
and the weights from share prices, which are not here.

## 2. What the authors published
The working paper only. Searched on 22 and 23 December 2026: the publication page and the author's research page (no code or
data file); DataCite, which covers Harvard Dataverse, openICPSR, Zenodo and Dryad (nothing); Zenodo by title (one unrelated
record); GitHub by title and by author (nothing); OSF (nothing on 22 December, not asked again).

## 3. What was improved
All code is in `improved/code/`.
- **Exposure to AI software.** The open registry of the Brazilian patent office is compared with the task lists of the
  Ministry of Labor by the paper's text model. Every registration has the same weight.
- **The instrument.** Stack Overflow questions with an AI tag are counted by programming language and year and spread over
  occupations by their link with each language before 2003.
- **Employment.** The public employment records are read as a stream and added up by occupation and year.
- **The estimates.** First stage (Table 1), effect with equal weights (Table A18, panel A, columns 1 to 5) and parts of Tables 2 and A17.

**The step that is not here: the value of a registration.** In the paper's main version (Appendix C.4) software that matters more to
investors counts more. For owners listed on the stock market, the author takes the change in the share price, net of the market, between
the day a registration was filed and the day the patent office announced it. That change times the firm's market value, put in dollars
of 1982, gives the value, by the method of Kogan and others (2017). Software of other owners gets a value predicted from listed owners'
software with the same fields of use, technical classes and programming languages.

The share prices come from the Brazilian exchange, B3. Its terms of use allow personal use only and restrict computing an index from its
data (https://www.b3.com.br/pt_br/termos-de-uso-e-protecao-de-dados/termos-de-uso/).
For this reason the repository has no code that downloads or reads those prices and no number computed from them. An earlier local run
of this code used value weights. Its numbers are not given here. The change to equal weights was made after that run, because of the terms.

## 4. How it was checked
The outputs in this repository come from a run with equal weights on the saved files on 23 December 2026, repeated from a clean copy of
the repository with identical outputs. The checks were made by agents that did not write the first version of the code.
- **Signs.** The signs of the paper's numbers were read on the page images, because the text of the PDF loses them.
- **A second way.** The text model, the instrument and the regressions were computed again with separate code (exact singular values,
  another regression program): 0.446 for the first stage and -0.675 (0.313) for the region.
- **Tests on made-up files.** Ten, all passed: the steps run, the counts are exact, a planted effect comes back, the regression routine
  equals two standard formulas, and a run without a weights file gives equal weights.
- **Close to the paper.** 47,525 registrations for 1987 to 2024, against 47,427. 2,669 occupations with task lists, against 2,641.
- **Fell short, whole country.** The first stage is 0.445 against 0.390 (Table 1, column 2, with value weights), 14 percent above.
  There are 287 thousand AI questions, against about 235 thousand read off Figure 2.
  There are 46,489 unique tasks, against 49,660.
- **Fell short, and it matters.** In our data, exposure to AI software and exposure to other software move almost together
  (correlation 0.93 once the fixed effects are removed). With the second as a control, as in the paper's baseline, a rise of one standard
  deviation in our instrument goes with only 0.042 standard deviations more exposure to AI software. The estimates with this control
  rest on that small part.
- **One region.** The whole chain ran on the seven states of the North. With the paper's controls (except the one for U.S. patents) the
  effect is negative in all three versions computed. It is different from zero at the 5 percent level only in the version of Table A18.
  Without controls it is 0.049 (0.054), positive and not different from zero. The paper has 0.0448 there, with value weights. All rows are
  in `improved/out/table2.csv`, where a column says which weights the printed number uses.

## 5. What it does not do
- It does not reproduce the 2.2 percent, and it does not show that the 2.2 percent is wrong.
- The negative result in the North is not evidence about the whole country. The region is another population, and the instrument built
  here is not the paper's.
- It does not include the weights from share prices, the programming mailing lists or the control for U.S. AI patents. Even on the whole
  country the code would give the variant with equal weights (0.0208 in the paper), not the main number.
- It does not cover the versions with sector effects, ability, wage residuals, wage percentiles, task groups or the placebo tests.

## 6. Choices the paper does not state
Twenty-one choices are listed in `improved/out/choices.tsv`. The ones that matter most:
- Which software sets the link between a language and an occupation: AI software before 2003. This choice was made on Table 1,
  before any employment result was seen. The other reading gives a first stage of 0.673.
- The map from about 700 typed language names to tags is ours.
- Employment is the number of contracts open on 31 December, without public employers, computing occupations and the military.

## 7. How to get the data
Every source used is public and needs no account. The repository holds no data, and says only where each file is. The terms were read on
23 December 2026.

| Source | Obtained | Terms |
|---|---|---|
| Software registry, INPI open data | in full | Creative Commons, attribution, no derivatives 3.0. The files name authors and owners, persons included |
| Task lists, Ministry of Labor | in full | Creative Commons, attribution, no derivatives 3.0 |
| Employment records (RAIS), Ministry of Labor | North region, 2.14 GB of about 43 GB | Released to the public without names. The notes beside the files state no licence. One row is one job contract |
| Stack Overflow, a public copy of the data dump to 5 March 2023, then the public API to December 2024 | dates and tags of questions with an AI tag | Posts are under Creative Commons, attribution, share alike. The API has its own terms of use |
| Programming mailing lists | not obtained | The paper does not name them |

The outputs with one line per occupation and year or per small group of workers are left out as well. The code makes them again.

## 8. How to run it
Python 3.11 with pandas, numpy, scipy, scikit-learn, threadpoolctl, pyarrow, fsspec and aiohttp (statsmodels for the test), and
the programs curl and bsdtar. From the folder `improved/`, the commands are in `improved/README.md`. Apart from downloads, the whole run
takes about five minutes for the North region.

## 9. Files
- `improved/code/`: the steps, in order of number. `improved/test/`: the tests on made-up files and their result.
- `improved/inputs/SOURCES.tsv`: the address, size, date and checksum of each file used.
- `improved/out/`: `checks.txt`, `choices.tsv`, `registry_checks.csv`, `owner_counts.csv`, `first_stage.csv`, `first_stage_variants.tsv`,
  `table2.csv`.
