# Do Corrected Intrusion Detection Datasets Reach Their Users? A Bibliometric Measurement of CIC-IDS2017, CSE-CIC-IDS2018 and KDD Cup 99

Code and aggregated results of the study **Do Corrected Intrusion Detection Datasets Reach Their Users? A Bibliometric Measurement of CIC-IDS2017, CSE-CIC-IDS2018 and KDD Cup 99** (MS-2026-012).

Author: Mowafaq Salem Alzboon, College of Applied Medical Sciences, Amman Arab University, Jordan (m.alzboon@aau.edu.jo).

## Contents
- `code/` — the analysis code that produced the results.
- `results/tables/` — the frozen result tables reported in the paper (aggregated numbers only; no individual-level records).
- `SHA256SUMS.json` — SHA-256 fingerprint of every file in this repository.

## Data
OpenAlex API yearly counts (queries in results/raw/queries.json). The source data are public and are not redistributed here; the code reads them from their public sources.

## How the analysis was run
PART 1 — The analysis that ran (local, 20/12/2026; frozen in 03_results/packages/sha256.json)

- Data: yearly counts of indexed works from the OpenAlex API, retrieved 20 December 2026 in the author's browser (03_results/raw/openalex_counts_20261220.csv; every filter in 03_results/raw/queries.json). Only counts were retrieved; no full texts were read.
- Works used as anchors (OpenAlex IDs): the CIC-IDS2017 / CSE-CIC-IDS2018 release paper (Sharafaldin, Lashkari & Ghorbani 2018, W2789828921); four published corrections or audits of these data (Engelen, Rimmer & Joosen 2021, W3180062783; Liu, Engelen et al. 2022, W4309346044; Lanvin et al. 2023, W4296979494; a 2023 study of faulty use of CIC-IDS2017, W4390331182); and Tavallaee et al. 2009 (W2099940443), which introduced NSL-KDD as the corrected successor of KDD Cup 99.
- Code: uptake.py (SHA-256 82226b9a…), run on the saved counts; Wilson 95 percent intervals; binomial logistic trend of each share on calendar year (odds ratio per year), complete years only (to 2025); 2026 is incomplete and shown separately.
- Measures (T1 by year, T2 trends, T3 years since correction, T4 pooled):
  (a) among works citing the CIC release paper, the share also citing at least one correction (from 2021);
  (b) among works naming CIC-IDS2017 in title or abstract, the share citing a correction; (c) the same for CSE-CIC-IDS2018;
  (d) among works naming CIC-IDS2017, the share whose title or abstract signals a corrected, improved, cleaned or relabelled version or names Engelen;
  (e) among works naming any KDD dataset (KDD99 variants or NSL-KDD), the share naming KDD99 without NSL-KDD (from 2009);
  (f) among KDD99-without-NSL-KDD works, the share citing Tavallaee 2009.

- NOT done: reading or coding of full texts; checking which data file each study actually used; deduplication of preprints and published versions beyond what OpenAlex merges; any field or venue breakdown. The paper must state that all measures are proxies: citing a correction does not prove use of corrected data, and not citing it does not prove use of the faulty release.

## License
Code: MIT License. Result tables: CC BY 4.0.

## Citation
Please cite the article (details will be added on publication) and this repository's DOI.
