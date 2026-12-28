# Global Google DMCA Ground-Truth Study (1,000,000 Top Domains Live SERP Audit)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25703063.svg)](https://doi.org/10.5281/zenodo.25703063)
[![Data & Charts License: CC BY 4.0](https://img.shields.io/badge/Data%20%26%20Charts-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0003--4276--2265-A6CE39.svg)](https://orcid.org/0009-0003-4276-2265)
[![Release](https://img.shields.io/badge/Release-v2026.12%20(N%3D1%2C044%2F1%2C050)-0ea5e9.svg)](data/2026-12/)

Open, de-identified empirical dataset and replication code published by **DMCA AI Co., Ltd.** (U.S. Copyright Office Designated Agent `#DMCA-1070366`), auditing the **Majestic Million (Top 1,000,000 global domains)** against Google's complete **Web Search Copyright Removals Transparency Report** archive (snapshot `2026-12-25 20:24:20 GMT`) and double-checking historical archive counts directly against **live Google Search results** (`seed = 20261227`, **`1,044 / 1,050 = 99.43%`** verified live).

- **Permanent Zenodo Concept DOI (All Versions):** https://doi.org/10.5281/zenodo.25703063 (Version `v2026.12` DOI: https://doi.org/10.5281/zenodo.25703064)
- **Full Interactive Report & Copy-Ready Press Quotes:** https://dmcaai.com/en/global-google-dmca-study/
- **Official Press Kit & High-Res Assets:** https://dmcaai.com/en/press-kit/
- **Companion National Tax-ID Control Repository:** https://github.com/dmcaai/vietnam-ecommerce-dmca-study (`DOI: 10.5281/zenodo.25295862`)
- **Live 3-Layer Google Index & Lumen DMCA Diagnostic Tool:** https://dmcaai.com/en/check-dmca/

---

## Executive Findings — Release `v2026.12` (December 28, 2026)

Being named in Google's DMCA Transparency Report does **not** mean a website was removed from Google Search — and historical `urls_removed > 0` counts vastly overstate visible live de-indexation today:

| Verification Layer (Snapshot Dec 25–28, 2026) | Global Top 1,000,000 (Majestic Million) | Independent Tax-ID Control (`online.gov.vn`, 57,831 Roots) |
| :--- | ---: | ---: |
| **Layer 1 · Named in Any Google DMCA Report** | **245,399** (`24.54%`) | **5,597** (`9.68%`) |
| ↳ *Zero URLs Removed by Google (`urls_removed = 0`)* | **147,656** (`60.17%` of reported) | **2,833** (`50.62%` of reported) |
| **Layer 2 · Historical `urls_removed > 0` (2011–2026)** | **97,743** (`9.77%` · `2.97B` URLs) | **2,764** (`4.78%` · `705` in 2025–26) |
| **Layer 3 · Mutually Exclusive Live Google SERP State (= 100%)** | *Weighted `S1 + S2` (`n = 395 / 400`)* | *Weighted `S4 + S5` (`n = 350 / 350`)* |
| ↳ Cleanly Indexed on Page 1 (`CLEAN_INDEXED_PAGE1`) | **88.05%** | **83.70%** |
| ↳ Active Live DMCA Notice + Indexed (`ACTIVE_DMCA_INDEXED`) | **5.65%** | **1.87%** |
| ↳ Active Live DMCA Full Wipeout (`ACTIVE_DMCA_FULL_WIPEOUT`) | **0.31%** | **0.10%** |
| ↳ De-Indexed Without DMCA Footer (`DEINDEXED_NO_NOTICE`) | **5.99%** *(82% HTTP dead)* | **14.33%** *(79% HTTP dead)* |
| **Layer 4 · Total Live Page-1 Active DMCA Today** | **5.96%** (~5,825 sites · **16.8× gap**) | **1.97%** (~54 sites · **50.8× gap**) |

### Four Headline Laws Verified Empirically
1. **60.17% Zero-Removal Majority:** Nearly 1 in 4 Top-1M global domains (`245,399`) appeared in Google DMCA reports, yet **`60.17%` (`147,656`) had zero URLs removed**. Among non-mega SMEs (`< 1,000` notices) in the Tax-ID-verified control group, **`78.71%`** of resolved URLs received a **No Action** disposition.
2. **16.8×–50.8× Live SERP Overstatement Gap:** Only **`5.96%`** weighted (`~5,825` sites, or `0.58%` of the Top 1M) still show a live page-1 DMCA footer today. On the Tax-ID control group, weighted sampling projected **`~54` sites** — independently replicating our separate 100% national live census (`57–59` sites).
3. **Zero Pre-2023 Survival (`0 / 182`):** Across all `182` historically delisted domains whose latest notice occurred in `2011–2022` (`126` Global + `56` Tax-ID control), **`0.00%` (`0/182`)** still showed a live page-1 DMCA footer in December 2026.
4. **The 100-URL Visibility Cliff (`28×` Surge) & Hostname-Regex Failure (`S3`):** Across `N = 944` positive-strata domains, live page-1 DMCA visibility jumped from **`0.75%`** (`1 URL`) to **`20.99%`** (`101+ URLs`, accounting for `2/2` full wipeouts). Even after applying 6 domain-keyword/rank exclusions to the Majestic Million (`S3`, `n = 200`), **`30.0%`** were still targeted by creator-leak removal agencies and **`22.0%`** were dead/redirected.

### Calibration & Detector Validation Controls
- **Negative Control (`S6a + S6b`, `n = 100/100`, `urls_removed = 0`):** **`0.00%` (`0/100`)** live DMCA false positives; **`100.0%` (`88/88`)** clean indexation among HTTP-live sites.
- **Harvard Lumen Provenance:** **`37 / 38` (`97.37%`)** live `ACTIVE_DMCA` hits unwrapped verifiable public **Lumen Database Notice IDs** via HTTP 302 redirect inspection directly from Google's legal footer.

---

## Press-Ready Charts (`CC BY 4.0` — Vector SVG & 2400×1350 PNG)

All four editorial charts are included in [`charts/`](charts/) for free republication with attribution to **DMCA AI (`dmcaai.com`)**:

![Figure 1 — Google Transparency Report vs. Live Google Search Reality Gap](charts/chart-1-gtr-vs-live-google-funnel-2026.png)

| Figure | PNG (2400×1350) | Vector SVG | Topic |
| :--- | :--- | :--- | :--- |
| **Figure 1** | [`chart-1-gtr-vs-live-google-funnel-2026.png`](charts/chart-1-gtr-vs-live-google-funnel-2026.png) | [`SVG`](charts/chart-1-gtr-vs-live-google-funnel-2026.svg) | 4-Layer Reality Funnel (`16.8×` Global / `50.8×` Control) |
| **Figure 2** | [`chart-2-dmca-serp-halflife-decay-2026.png`](charts/chart-2-dmca-serp-halflife-decay-2026.png) | [`SVG`](charts/chart-2-dmca-serp-halflife-decay-2026.svg) | SERP Half-Life Decay (`0/182` pre-2023 survival) |
| **Figure 3** | [`chart-3-100-url-cliff-threshold-2026.png`](charts/chart-3-100-url-cliff-threshold-2026.png) | [`SVG`](charts/chart-3-100-url-cliff-threshold-2026.svg) | The 100-URL Cliff (`0.75%` → `20.99%`, `28×` jump) |
| **Figure 4** | [`chart-4-dataset-cleanliness-global-vs-registry-2026.png`](charts/chart-4-dataset-cleanliness-global-vs-registry-2026.png) | [`SVG`](charts/chart-4-dataset-cleanliness-global-vs-registry-2026.svg) | Heuristic Top-1M Filtering (`S3`) vs. Tax-ID Control (`S4`) |

---

## Repository Structure & Cryptographic Verification (`SHA-256`)

This repository uses an **evergreen, year-free permanent URL** (`github.com/dmcaai/global-google-dmca-study`) so academic citations, newsroom links, and Zenodo Concept DOIs never break across future annual releases (`v2026.12`, `v2027.xx`, ...).

```text
.
├── .zenodo.json                                                # Zenodo Concept DOI deposit metadata
├── CITATION.cff                                                # GitHub native citation file (v1.2.0)
├── LICENSE                                                     # Dual license: Data/Charts CC BY 4.0, Code MIT
├── dataset-metadata.json                                       # Open-dataset catalog metadata
├── data/
│   ├── latest/
│   │   ├── dmcaai-global-1m-google-dmca-study.csv              # Always points to newest verified release
│   │   ├── global-google-dmca-study-summary.json               # Structured JSON with Wilson 95% CIs
│   │   └── SHA256SUMS.txt
│   └── 2026-12/
│       ├── dmcaai-global-1m-google-dmca-study-2026.csv         # Immutable Dec 2026 release
│       ├── global-google-dmca-study-2026-summary.json          # Immutable Dec 2026 release
│       └── SHA256SUMS.txt
├── charts/                                                     # 4 press charts (SVG + 2400×1350 PNG)
└── scripts/
    ├── 08_ground_truth_double_check.py                         # Deterministic 7-stratum sampler & verifier (seed=20261227)
    ├── generate_study_assets_2026_12.py                        # CSV, JSON & editorial chart builder
    └── verify_checksums.py                                     # Zero-dependency integrity verifier
```

### Verify Checksums & Probability Invariants Locally

```bash
python3 scripts/verify_checksums.py
```

- `dmcaai-global-1m-google-dmca-study-2026.csv` — `SHA-256`: `dba32cdbe23715bc502442100561df4c214102c3db167fd9a3834c4f6230d251`
- `global-google-dmca-study-2026-summary.json` — `SHA-256`: `bb9bacdd772d3dacf66cf6e3197f07071185614d88e47039576fc557691dd6d5`

---

## Conflict-of-Interest, Privacy & Neutrality Disclosure

- **Funding & Commercial Interest:** Self-funded by **DMCA AI Co., Ltd.** (`#DMCA-1070366`), which operates commercial `17 U.S.C. § 512(g)` counter-notice and `§ 512(c)` takedown services. All macro inputs originate from third-party public datasets (`Google Transparency Report`, `Majestic Million`, `online.gov.vn`), sampling used a fixed deterministic PRNG seed (`20261227`), negative controls were verified alongside positive strata, and heuristic filter limitations (`S3`) are reported transparently.
- **Zero Third-Party Privacy Leak:** All datasets in `data/` are 100% aggregated and de-identified. Zero individual victim domain names, business names, or tax identifiers are published.
- **Editorial Neutrality:** Appearing in Google Transparency Report or grouping public `Reporting Organization` metadata into neutral ecosystem categories does **not** constitute a legal finding of copyright infringement or improper filing. DMCA AI is not a law firm; this repository provides empirical research data, not legal advice.

---

## How to Cite

### APA 7th Edition
> Nguyen, T. K., & DMCA AI Research Group. (2026). *Global Google DMCA ground-truth study: 1,000,000 top domains cross-checked against live Google Search* (Version 2026.12) [Data set]. Zenodo / DMCA AI Co., Ltd. (#DMCA-1070366). https://doi.org/10.5281/zenodo.25703063

### BibTeX
```bibtex
@dataset{nguyen2026globaldmca1m,
  author    = {Nguyen, Thanh Khiet and {DMCA AI Research Group}},
  title     = {Global Google DMCA Ground-Truth Study: 1,000,000 Top Domains Cross-Checked Against Live Google Search},
  year      = {2026},
  month     = {dec},
  version   = {2026.12},
  publisher = {Zenodo / DMCA AI Co., Ltd. (USCO Designated Agent \#DMCA-1070366)},
  doi       = {10.5281/zenodo.25703063},
  url       = {https://dmcaai.com/en/global-google-dmca-study/},
  note      = {CC BY 4.0; Version v2026.12 DOI: 10.5281/zenodo.25703064; N=1,044/1,050 live verified (seed=20261227); CSV SHA-256: dba32cdbe23715bc502442100561df4c214102c3db167fd9a3834c4f6230d251}
}
```
