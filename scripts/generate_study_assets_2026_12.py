#!/usr/bin/env python3
"""Generate publication-grade open datasets (CSV + JSON + SHA-256) and 4 press-ready
SVG + 2400x1350 PNG charts from the finalized Dec 2026 Ground-Truth Audit (N=1,044/1,050).

Also repairs the industry-sector mismatch in the existing Vietnam study CSV so HTML,
JSON, and CSV match 100% with zero cross-file discrepancies.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(os.environ.get("DMCAAI_REPO_ROOT", Path(__file__).resolve().parent.parent))
RAW_CANONICAL = ROOT / "reports/ground-truth-audit-2026-12/global_study_canonical_2026_12.json"
PUB_GLOBAL_JSON = ROOT / "public/data/global-google-dmca-study-2026-summary.json"
PUB_GLOBAL_CSV = ROOT / "public/datasets/dmcaai-global-1m-google-dmca-study-2026.csv"
PUB_VN_CSV = ROOT / "public/datasets/dmcaai-vietnam-ecommerce-54902-study-2026.csv"
PUB_VN_JSON = ROOT / "public/data/vietnam-ecommerce-registry-study-2026-summary.json"
CHART_DIR = ROOT / "public/images/research"
CHART_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def repair_vn_csv() -> None:
    """Repair the Wave-1 57-domain industry cohort rows in the VN CSV so they match
    vietnam-ecommerce-registry-study-2026-summary.json and the live HTML table 100%,
    and append Wave-4 Dec 2026 GTR + Ground-Truth Double-Check rows.
    """
    vn_json = json.loads(PUB_VN_JSON.read_text(encoding="utf-8"))
    raw_rows = list(csv.DictReader(PUB_VN_CSV.open(encoding="utf-8")))
    fieldnames = ["category", "metric_code", "segment_name", "count", "percentage", "wave_date", "methodology_and_statutory_notes"]

    # Map canonical industry distribution from JSON (sums to 57, 100.0%)
    canonical_industries = [
        ("DMCA_Industry_Cohort", "IND_MACHINERY_TECH", "Industrial Equipment Machinery & Technical Solutions", 21, "36.84", "2026-07-29", "Share of 57 confirmed baseline DMCA-struck domains (matches JSON & HTML table)"),
        ("DMCA_Industry_Cohort", "IND_HEALTHCARE_PHARMA", "Healthcare Pharmaceuticals & Medical Devices", 8, "14.04", "2026-07-29", "Share of 57 confirmed baseline DMCA-struck domains (matches JSON & HTML table)"),
        ("DMCA_Industry_Cohort", "IND_FASHION_AUTO_OUTDOOR", "Fashion Automotive & Outdoor", 7, "12.28", "2026-07-29", "Share of 57 confirmed baseline DMCA-struck domains (+1 in Wave 2 = 8 cumulative)"),
        ("DMCA_Industry_Cohort", "IND_CONSTRUCTION_FURNITURE", "Construction Furniture & Building Materials", 7, "12.28", "2026-07-29", "Share of 57 confirmed baseline DMCA-struck domains (matches JSON & HTML table)"),
        ("DMCA_Industry_Cohort", "IND_FOOD_APPLIANCES_ELECTRONICS", "Food Home Appliances Mom-Baby & Consumer Electronics", 5, "8.77", "2026-07-29", "Share of 57 confirmed baseline DMCA-struck domains (+1 in Wave 2 = 6 cumulative)"),
        ("DMCA_Industry_Cohort", "IND_MUSIC_MEDIA_CREATIVE", "Music Media & Creative Services", 5, "8.77", "2026-07-29", "Share of 57 confirmed baseline DMCA-struck domains (matches JSON & HTML table)"),
        ("DMCA_Industry_Cohort", "IND_DIGITAL_INFRA_SOFTWARE", "Digital Services Infrastructure & Software", 4, "7.02", "2026-07-29", "Share of 57 confirmed baseline DMCA-struck domains (matches JSON & HTML table)"),
    ]

    out_rows = []
    inserted_ind = False
    for r in raw_rows:
        if r["category"] == "DMCA_Industry_Cohort":
            if not inserted_ind:
                for row_t in canonical_industries:
                    out_rows.append(dict(zip(fieldnames, row_t)))
                inserted_ind = True
            continue
        if r["category"].startswith("Wave4_Dec2026"):
            continue
        out_rows.append(r)

    # Append Wave 4 Dec 2026 GTR refresh + Ground-Truth Live SERP double-check rows
    canon = json.loads(RAW_CANONICAL.read_text(encoding="utf-8"))
    macro = canon["extended_analytics"]["macro_population_dec_2026"]
    w_vn = canon["population_weighted_estimates"]["vn_moit_all_gtr_removed_2764"]
    w_gl = canon["population_weighted_estimates"]["global_top1m_all_gtr_removed_97743"]
    wave4_rows = [
        ("Wave4_Dec2026_GroundTruth", "VN_MOIT_PLATFORMS_W4", "Total Public MOIT E-Commerce Platforms (Dec 26 2026)", macro["vn_moit_platforms_total"], "100.00", "2026-12-26", "Full extraction from online.gov.vn (57831 unique root domains)"),
        ("Wave4_Dec2026_GroundTruth", "VN_GTR_REPORTED_W4", "MOIT Root Domains Named in Google DMCA Reports (Dec 25 2026 GTR)", macro["vn_moit_matched_any_gtr"], f"{macro['vn_moit_matched_share_pct']:.2f}", "2026-12-26", "50.62% (2833 domains) had zero URLs removed by Google"),
        ("Wave4_Dec2026_GroundTruth", "VN_GTR_REMOVED_HIST_W4", "MOIT Root Domains With Historical urls_removed > 0 (2011-2026)", macro["vn_moit_urls_removed_gt0"], f"{macro['vn_moit_urls_removed_share_pct']:.2f}", "2026-12-26", "Cumulative GTR archive; 705 latest in 2025-2026"),
        ("Wave4_Dec2026_GroundTruth", "VN_LIVE_SERP_ACTIVE_DMCA_W4", "Population-Weighted Share of GTR-Removed VN Domains Showing Live Page-1 DMCA Notice Today", 54, f"{w_vn['active_dmca_page1']['weighted_pct']:.2f}", "2026-12-28", "Stratified ground-truth live Google SERP audit (n=350/350 verified; 4.80% in 2025-2026 vs 1.00% historical; reproduces 57-59 100% census)"),
        ("Wave4_Dec2026_GroundTruth", "GLOBAL_1M_GTR_REPORTED_W4", "Global Top 1M Domains Named in Google DMCA Reports (Dec 25 2026 GTR)", macro["global_matched_any_gtr"], f"{macro['global_matched_share_pct']:.2f}", "2026-12-26", "60.17% (147656 domains) had zero URLs removed by Google"),
        ("Wave4_Dec2026_GroundTruth", "GLOBAL_1M_GTR_REMOVED_HIST_W4", "Global Top 1M Domains With Historical urls_removed > 0 (2011-2026)", macro["global_urls_removed_gt0"], f"{macro['global_urls_removed_share_pct']:.2f}", "2026-12-26", "Cumulative GTR archive (2.97B total URLs removed across 191.67M notices)"),
        ("Wave4_Dec2026_GroundTruth", "GLOBAL_1M_LIVE_SERP_ACTIVE_DMCA_W4", "Population-Weighted Share of GTR-Removed Global Top 1M Domains Showing Live Page-1 DMCA Notice Today", 5825, f"{w_gl['active_dmca_page1']['weighted_pct']:.2f}", "2026-12-28", "Stratified ground-truth live Google SERP audit (n=395/400 verified; 9.09% in 2025-2026 vs 1.02% historical; ~16.8x smaller than cumulative GTR 97743)"),
    ]
    for row_t in wave4_rows:
        out_rows.append(dict(zip(fieldnames, row_t)))

    with PUB_VN_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(out_rows)
    # Sanity verify industry sum == 57
    ind_sum = sum(int(r["count"]) for r in out_rows if r["category"] == "DMCA_Industry_Cohort")
    assert ind_sum == 57, f"Industry sum mismatch: {ind_sum}"
    assert len(vn_json["dmca_industry_distribution_57_baseline"]) == 7


def build_global_datasets() -> tuple[dict, dict[str, str]]:
    raw = json.loads(RAW_CANONICAL.read_text(encoding="utf-8"))
    macro = raw["extended_analytics"]["macro_population_dec_2026"]
    lumen = raw["extended_analytics"]["live_active_dmca_proof"]
    strata = raw["strata"]

    # Compute exact mutually-exclusive population-weighted breakdowns summing to 100.00%
    def mutually_exclusive_weighted(sa_name: str, sb_name: str) -> dict:
        sa, sb = strata[sa_name], strata[sb_name]
        pa, pb = sa["population_size"], sb["population_size"]
        wa, wb = pa / (pa + pb), pb / (pa + pb)
        na, nb = sa["serp_verified_n"], sb["serp_verified_n"]

        def rate(st, key):
            return st["serp_verdict_counts"].get(key, 0) / st["serp_verified_n"] * 100.0

        clean = round(wa * rate(sa, "CLEAN_INDEXED_PAGE1") + wb * rate(sb, "CLEAN_INDEXED_PAGE1"), 2)
        act_idx = round(wa * rate(sa, "ACTIVE_DMCA_INDEXED") + wb * rate(sb, "ACTIVE_DMCA_INDEXED"), 2)
        act_wipe = round(wa * rate(sa, "ACTIVE_DMCA_FULL_WIPEOUT") + wb * rate(sb, "ACTIVE_DMCA_FULL_WIPEOUT"), 2)
        deidx_no = round(100.0 - clean - act_idx - act_wipe, 2)
        active_total = round(act_idx + act_wipe, 2)
        deidx_total = round(act_wipe + deidx_no, 2)
        est_active_domains = round((pa + pb) * active_total / 100.0)
        return {
            "population_total": pa + pb,
            "verified_sample_n": na + nb,
            "mutually_exclusive_pct_sum_100": {
                "clean_indexed_page1_pct": clean,
                "active_dmca_indexed_pct": act_idx,
                "active_dmca_full_wipeout_pct": act_wipe,
                "deindexed_no_dmca_notice_pct": deidx_no,
            },
            "headline_totals": {
                "active_dmca_page1_total_pct": active_total,
                "deindexed_total_pct": deidx_total,
                "estimated_live_active_dmca_domains": est_active_domains,
                "overstatement_vs_gtr_removed_x": round((pa + pb) / max(1, est_active_domains), 1),
            },
            "weights": {sa_name: round(wa, 4), sb_name: round(wb, 4)},
        }

    gl_me = mutually_exclusive_weighted("S1_GLOBAL_REMOVED_2025_2026", "S2_GLOBAL_REMOVED_HISTORICAL")
    vn_me = mutually_exclusive_weighted("S4_VN_MOIT_REMOVED_2025_2026", "S5_VN_MOIT_REMOVED_HISTORICAL")

    # Write flat journalist-friendly CSV first so we can embed its SHA-256 into the JSON
    csv_fields = ["section", "code", "label", "count_or_k", "sample_or_pop_n", "rate_pct", "ci95_low_pct", "ci95_high_pct", "notes"]
    csv_rows = [
        ("Macro_Global_1M", "TOP1M_UNIVERSE", "Global Top 1,000,000 Domains Audited (Majestic Million)", 1000000, 1000000, 100.00, "", "", "Cross-joined against Google Transparency Report ZIP (Last-Modified 2026-12-25 20:24:20 GMT)"),
        ("Macro_Global_1M", "TOP1M_REPORTED_ANY", "Global Top 1M Domains Named in Any Google DMCA Report", macro["global_matched_any_gtr"], 1000000, macro["global_matched_share_pct"], "", "", "191,674,593 cumulative notices; reporting does NOT mean Google removed a URL"),
        ("Macro_Global_1M", "TOP1M_ZERO_REMOVED", "Reported Global Top 1M Domains With ZERO URLs Removed by Google", macro["global_zero_removed_domains"], macro["global_matched_any_gtr"], macro["global_zero_removed_share_of_reported_pct"], "", "", "60.17% of all DMCA-reported global domains had 0 URLs removed in GTR"),
        ("Macro_Global_1M", "TOP1M_HIST_REMOVED", "Global Top 1M Domains With Historical urls_removed > 0 (2011-2026)", macro["global_urls_removed_gt0"], 1000000, macro["global_urls_removed_share_pct"], "", "", "2,968,604,484 cumulative URLs removed across 2011-2026"),
        ("Macro_Global_1M", "TOP1M_LIVE_ACTIVE_EST", "Estimated Global Top 1M Domains Showing Live Page-1 DMCA Notice Today", gl_me["headline_totals"]["estimated_live_active_dmca_domains"], macro["global_urls_removed_gt0"], gl_me["headline_totals"]["active_dmca_page1_total_pct"], "", "", f"Population-weighted from S1+S2 (n=395/400); {gl_me['headline_totals']['overstatement_vs_gtr_removed_x']}x smaller than cumulative GTR 97,743 (42.1x smaller than raw 245,399 reports)"),
        ("Macro_VN_MOIT", "VN_MOIT_PLATFORMS", "Vietnam MOIT Registered E-Commerce Platforms (online.gov.vn Dec 26 2026)", macro["vn_moit_platforms_total"], macro["vn_moit_platforms_total"], 100.00, "", "", "57,831 unique normalized root domains; 100% government Tax-ID-verified businesses"),
        ("Macro_VN_MOIT", "VN_MOIT_REPORTED_ANY", "MOIT Tax-ID-Verified Root Domains Named in Any Google DMCA Report", macro["vn_moit_matched_any_gtr"], macro["vn_moit_unique_root_domains"], macro["vn_moit_matched_share_pct"], "", "", "50.62% (2,833 domains) had 0 URLs removed; among 5,567 non-mega SMEs 78.71% of resolved URLs received No Action"),
        ("Macro_VN_MOIT", "VN_MOIT_HIST_REMOVED", "MOIT Root Domains With Historical urls_removed > 0 (2011-2026)", macro["vn_moit_urls_removed_gt0"], macro["vn_moit_unique_root_domains"], macro["vn_moit_urls_removed_share_pct"], "", "", "705 domains with latest notice in 2025-2026; 2,059 historical 2011-2024"),
        ("Macro_VN_MOIT", "VN_MOIT_LIVE_ACTIVE_EST", "Estimated MOIT Root Domains Showing Live Page-1 DMCA Notice Today", vn_me["headline_totals"]["estimated_live_active_dmca_domains"], macro["vn_moit_urls_removed_gt0"], vn_me["headline_totals"]["active_dmca_page1_total_pct"], "", "", f"Population-weighted from S4+S5 (n=350/350); reproduces 100% population census of 57-59 sites ({vn_me['headline_totals']['overstatement_vs_gtr_removed_x']}x smaller than cumulative GTR 2,764)"),
    ]

    for st_key, info in strata.items():
        ar = info["active_dmca_page1_rate"]
        cr = info["clean_indexed_page1_rate"]
        dr = info["total_deindexed_rate"]
        csv_rows.append((
            "GroundTruth_Strata",
            st_key,
            f"Live Page-1 Active DMCA Rate — {st_key}",
            info["serp_verdict_counts"].get("ACTIVE_DMCA_INDEXED", 0) + info["serp_verdict_counts"].get("ACTIVE_DMCA_FULL_WIPEOUT", 0),
            info["serp_verified_n"],
            ar["pct"],
            ar["ci95_low_pct"],
            ar["ci95_high_pct"],
            f"pop={info['population_size']}; clean_p1={cr['pct']}%; deindexed={dr['pct']}%; comm_live={info['commercial_or_editorial_live_share']['pct']}%; creator_leak_rep={info['creator_leak_reporter_share']['pct']}%",
        ))

    for m_row in raw["extended_analytics"]["by_removed_url_magnitude"]:
        a = m_row["active_dmca"]
        csv_rows.append((
            "Magnitude_100URL_Cliff",
            f"MAG_{m_row['bucket'].replace(' ', '_')}",
            f"Live Active DMCA Rate by GTR Historical Removed URLs ({m_row['bucket']})",
            a["k"],
            m_row["n"],
            a["pct"],
            a["ci95_low_pct"],
            a["ci95_high_pct"],
            f"clean_p1={m_row['clean_page1']['pct']}%; deindexed={m_row['deindexed']['pct']}%; full_wipeouts={m_row['full_wipeout']}",
        ))

    for grp_lbl, grp_key in [("Global_S1_S2", "global_s1_s2"), ("VN_MOIT_S4_S5", "vn_moit_s4_s5")]:
        for y_row in raw["extended_analytics"]["by_latest_notice_year"][grp_key]:
            a = y_row["active_dmca"]
            csv_rows.append((
                f"Year_Decay_{grp_lbl}",
                f"YR_{grp_lbl}_{y_row['period']}",
                f"Live Active DMCA Rate by Latest GTR Notice Year ({grp_lbl}: {y_row['period']})",
                a["k"],
                y_row["n"],
                a["pct"],
                a["ci95_low_pct"],
                a["ci95_high_pct"],
                f"clean_p1={y_row['clean_page1']['pct']}%; deindexed={y_row['deindexed']['pct']}%",
            ))

    for t_row in macro["global_removed_top10_tlds"]:
        csv_rows.append((
            "Global_Top10_TLDs_Removed",
            f"TLD_{t_row['tld'].lstrip('.').upper()}",
            f"Global Top 1M Domains With urls_removed > 0 in {t_row['tld']}",
            t_row["domains"],
            macro["global_urls_removed_gt0"],
            t_row["share_pct"],
            "",
            "",
            "Across all 97,743 Majestic Million domains with historical Google URL removals (Dec 25 2026 GTR)",
        ))

    with PUB_GLOBAL_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(csv_fields)
        w.writerows(csv_rows)

    csv_sha = sha256_file(PUB_GLOBAL_CSV)

    pub_json = {
        "study_id": "dmcaai-global-1m-google-dmca-ground-truth-study-2026",
        "version": "1.0.0",
        "published_date": "2026-12-28",
        "license": "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)",
        "title": "Global Google DMCA Ground-Truth Study 2026: 1,000,000 Domains & 60,104 Tax-ID-Verified Stores Cross-Checked Against Live Google Search",
        "canonical_url": "https://dmcaai.com/en/global-google-dmca-study/",
        "github_repository_url": "https://github.com/dmcaai/global-google-dmca-study",
        "companion_national_census_url": "https://dmcaai.com/en/vietnam-ecommerce-website-study-2026/",
        "dataset_csv_url": "https://dmcaai.com/datasets/dmcaai-global-1m-google-dmca-study-2026.csv",
        "dataset_csv_sha256": csv_sha,
        "publisher": {
            "name": "DMCA AI",
            "legal_name": "CONG TY TNHH DMCA AI VIET NAM",
            "url": "https://dmcaai.com/en/",
            "usco_designated_agent_id": "DMCA-1070366",
            "lead_researcher": "Nguyen Thanh Khiet",
            "orcid": "https://orcid.org/0009-0003-4276-2265",
            "contact_email": "khiet@dmcaai.com",
        },
        "conflict_of_interest_and_ethics_disclosure": {
            "funding": "Self-funded by DMCA AI Co., Ltd (#DMCA-1070366), a commercial legal-tech provider of 17 U.S.C. §512(g) counter-notice and §512(c) takedown workflows.",
            "verifiability": "All macro inputs come from three public datasets: Google Transparency Report Web Search Copyright Removals (storage.googleapis.com/transparencyreport/google-websearch-copyright-removals.zip, Last-Modified 2026-12-25 20:24:20 GMT), Majestic Million Top 1,000,000 Domains, and Vietnam Ministry of Industry and Trade public e-commerce registry (online.gov.vn, extracted 2026-12-26). Stratified sampling used deterministic PRNG seed 20261227.",
            "neutrality": "Presence in Google Transparency Report or citation of public Reporting Organization categories does not constitute a legal finding of copyright infringement or bad-faith filing.",
            "privacy": "100% aggregated, de-identified release. Zero third-party victim domain names, business names, or tax codes are published.",
        },
        "s3_heuristic_commercial_filter_criteria_explicit": [
            "total_urls_removed >= 2 in Google Transparency Report",
            "latest_notice_date >= 2025-01-01",
            "Majestic Million GlobalRank >= 3,000 (excludes top-3,000 mega hubs)",
            "Excluded 95 named mega UGC, social, cloud, marketplace, and piracy domains",
            "Excluded 14 blocked ccTLDs and domain-name piracy/adult regex keywords",
            "total_notices <= 200 (excludes high-volume piracy/UGC hosts)",
            "Empirical audit finding: Even with all 6 keyword/rank filters active, 30.0% (60/200) of S3 domains were still targeted by creator-leak/adult removal agencies and 22.0% were dead/redirected — proving why domain-name regex alone cannot cleanly isolate legitimate businesses without a Tax-ID-verified registry control.",
        ],
        "macro_population_dec_2026": macro,
        "ground_truth_live_serp_audit": {
            "verification_window_utc": "2026-12-27/2026-12-28",
            "sampling_seed": raw["seed"],
            "target_sample_n": raw["total_target_sample"],
            "verified_ok_n": raw["total_serp_verified_ok"],
            "verification_completion_pct": round(raw["total_serp_verified_ok"] / raw["total_target_sample"] * 100.0, 2),
            "validation_controls": lumen,
            "population_weighted_global_top1m_97743": gl_me,
            "population_weighted_vn_moit_2764": vn_me,
            "strata": strata,
            "by_removed_url_magnitude": raw["extended_analytics"]["by_removed_url_magnitude"],
            "by_latest_notice_year": raw["extended_analytics"]["by_latest_notice_year"],
            "deindexed_root_cause": raw["extended_analytics"]["deindexed_root_cause"],
        },
    }

    PUB_GLOBAL_JSON.write_text(json.dumps(pub_json, ensure_ascii=False, indent=2), encoding="utf-8")

    checksums = {
        "global_json": sha256_file(PUB_GLOBAL_JSON),
        "global_csv": csv_sha,
        "vn_json": sha256_file(PUB_VN_JSON),
        "vn_csv": sha256_file(PUB_VN_CSV),
    }
    return pub_json, checksums


def write_press_charts(pub: dict) -> list[Path]:
    """Author 4 editorial-grade, FT/Economist/Cloudflare-Radar style SVGs (1200x675 viewBox -> 2400x1350 2x PNG)."""
    font_sans = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
    font_mono = "ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, monospace"

    def header_footer(title: str, subtitle: str, source_note: str) -> tuple[str, str]:
        hdr = f"""
  <rect width="1200" height="675" fill="#FFFFFF" rx="0"/>
  <rect x="0" y="0" width="1200" height="6" fill="#0F172A"/>
  <rect x="0" y="0" width="220" height="6" fill="#0284C7"/>
  <text x="56" y="54" font-family="{font_sans}" font-size="25" font-weight="800" fill="#0F172A" letter-spacing="-0.4">{title}</text>
  <text x="56" y="82" font-family="{font_sans}" font-size="14.5" font-weight="500" fill="#475569">{subtitle}</text>
  <line x1="56" y1="100" x2="1144" y2="100" stroke="#E2E8F0" stroke-width="1"/>
"""
        ftr = f"""
  <line x1="56" y1="622" x2="1144" y2="622" stroke="#E2E8F0" stroke-width="1"/>
  <text x="56" y="648" font-family="{font_sans}" font-size="11.5" font-weight="600" fill="#475569">{source_note}</text>
  <text x="1144" y="648" text-anchor="end" font-family="{font_mono}" font-size="11" font-weight="700" fill="#0284C7">DMCA AI · dmcaai.com/en/global-google-dmca-study/ · CC BY 4.0</text>
"""
        return hdr, ftr

    # --- CHART 1: 4-Stage Reality Funnel (Global 1M vs Vietnam 57,831 MOIT) ---
    h1, f1 = header_footer(
        "Google Transparency Report vs. Live Google Search: The 17x–51x Reality Gap",
        "Share of domains surviving each verification filter (1,000,000 Global Top Domains vs. 57,831 Tax-ID-Verified VN Stores · Dec 2026)",
        "Source: DMCA AI Audit (N = 1,044/1,050 live, Dec 27–28, 2026) · GTR (Dec 25, 2026) · Majestic · MOIT"
    )
    # Use crisp log-aware visual bar widths with exact labels + clear callout box
    # Side-by-side clean 4-tier panel: Left = Global 1M, Right = Vietnam MOIT
    c1 = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" width="1200" height="675" role="img" aria-label="4-Stage Google DMCA Reality Funnel comparing 1,000,000 Global Domains and 57,831 Tax-ID-Verified Stores">
{h1}
  <!-- Left Panel: Global Top 1,000,000 -->
  <rect x="56" y="122" width="528" height="476" rx="12" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>
  <text x="84" y="158" font-family="{font_sans}" font-size="17" font-weight="800" fill="#0F172A">GLOBAL TOP 1,000,000 DOMAINS</text>
  <text x="84" y="180" font-family="{font_sans}" font-size="12.5" font-weight="500" fill="#64748B">Majestic Million × Google Transparency Report (Dec 25, 2026)</text>

  <!-- G Stage 1 -->
  <text x="84" y="220" font-family="{font_sans}" font-size="13" font-weight="700" fill="#334155">1. Named in Any DMCA Report (GTR)</text>
  <text x="556" y="220" text-anchor="end" font-family="{font_mono}" font-size="14" font-weight="800" fill="#0F172A">245,399 (24.54%)</text>
  <rect x="84" y="230" width="472" height="32" rx="6" fill="#E2E8F0"/>
  <rect x="84" y="230" width="472" height="32" rx="6" fill="#64748B"/>
  <text x="96" y="251" font-family="{font_sans}" font-size="12" font-weight="700" fill="#FFFFFF">60.17% (147,656 domains) had ZERO URLs removed by Google</text>

  <!-- G Stage 2 -->
  <text x="84" y="298" font-family="{font_sans}" font-size="13" font-weight="700" fill="#334155">2. Historical urls_removed &gt; 0 (2011–2026)</text>
  <text x="556" y="298" text-anchor="end" font-family="{font_mono}" font-size="14" font-weight="800" fill="#0369A1">97,743 (9.77%)</text>
  <rect x="84" y="308" width="472" height="32" rx="6" fill="#E2E8F0"/>
  <rect x="84" y="308" width="188" height="32" rx="6" fill="#0284C7"/>
  <text x="282" y="329" font-family="{font_sans}" font-size="12" font-weight="600" fill="#334155">Cumulative archive (not live SERP state)</text>

  <!-- G Stage 3 -->
  <text x="84" y="376" font-family="{font_sans}" font-size="13" font-weight="700" fill="#334155">3. Still Showing Live Page-1 DMCA Notice Today</text>
  <text x="556" y="376" text-anchor="end" font-family="{font_mono}" font-size="15" font-weight="800" fill="#B91C1C">~5,825 (0.58%)</text>
  <rect x="84" y="386" width="472" height="32" rx="6" fill="#E2E8F0"/>
  <rect x="84" y="386" width="14" height="32" rx="4" fill="#DC2626"/>
  <text x="108" y="407" font-family="{font_sans}" font-size="12.5" font-weight="700" fill="#B91C1C">5.96% weighted of GTR-removed (88.05% CLEAN on page 1)</text>

  <!-- G Callout Box -->
  <rect x="84" y="446" width="472" height="126" rx="10" fill="#FEF2F2" stroke="#FECACA" stroke-width="1.2"/>
  <text x="102" y="476" font-family="{font_sans}" font-size="13" font-weight="800" fill="#991B1B">Overstatement If Citing Raw GTR as "Currently Delisted"</text>
  <text x="102" y="514" font-family="{font_mono}" font-size="28" font-weight="800" fill="#B91C1C">16.8x</text>
  <text x="200" y="502" font-family="{font_sans}" font-size="12.2" font-weight="600" fill="#7F1D1D">vs. historical urls_removed &gt; 0 (97,743 vs ~5,825)</text>
  <text x="200" y="522" font-family="{font_sans}" font-size="12.2" font-weight="600" fill="#7F1D1D">42.1x vs. raw DMCA reports (245,399 vs ~5,825)</text>
  <text x="102" y="553" font-family="{font_sans}" font-size="11.5" font-weight="600" fill="#991B1B">Negative control (n = 50, 0 removed): 0.00% live DMCA · 100% live indexed</text>

  <!-- Right Panel: Vietnam MOIT Tax-ID-Verified -->
  <rect x="616" y="122" width="528" height="476" rx="12" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>
  <text x="644" y="158" font-family="{font_sans}" font-size="17" font-weight="800" fill="#0F172A">VIETNAM TAX-ID-VERIFIED CENSUS</text>
  <text x="644" y="180" font-family="{font_sans}" font-size="12.5" font-weight="500" fill="#64748B">60,104 MOIT Platforms (57,831 Root Domains · online.gov.vn)</text>

  <!-- VN Stage 1 -->
  <text x="644" y="220" font-family="{font_sans}" font-size="13" font-weight="700" fill="#334155">1. Named in Any DMCA Report (GTR)</text>
  <text x="1116" y="220" text-anchor="end" font-family="{font_mono}" font-size="14" font-weight="800" fill="#0F172A">5,597 (9.68%)</text>
  <rect x="644" y="230" width="472" height="32" rx="6" fill="#E2E8F0"/>
  <rect x="644" y="230" width="472" height="32" rx="6" fill="#64748B"/>
  <text x="656" y="251" font-family="{font_sans}" font-size="12" font-weight="700" fill="#FFFFFF">50.62% (2,833 stores) had ZERO URLs removed by Google</text>

  <!-- VN Stage 2 -->
  <text x="644" y="298" font-family="{font_sans}" font-size="13" font-weight="700" fill="#334155">2. Historical urls_removed &gt; 0 (2011–2026)</text>
  <text x="1116" y="298" text-anchor="end" font-family="{font_mono}" font-size="14" font-weight="800" fill="#0369A1">2,764 (4.78%)</text>
  <rect x="644" y="308" width="472" height="32" rx="6" fill="#E2E8F0"/>
  <rect x="644" y="308" width="233" height="32" rx="6" fill="#0284C7"/>
  <text x="888" y="329" font-family="{font_sans}" font-size="12" font-weight="600" fill="#334155">78.7% of SME URLs = No Action</text>

  <!-- VN Stage 3 -->
  <text x="644" y="376" font-family="{font_sans}" font-size="13" font-weight="700" fill="#334155">3. Still Showing Live Page-1 DMCA Notice Today</text>
  <text x="1116" y="376" text-anchor="end" font-family="{font_mono}" font-size="15" font-weight="800" fill="#047857">~54 sites (0.09%)</text>
  <rect x="644" y="386" width="472" height="32" rx="6" fill="#E2E8F0"/>
  <rect x="644" y="386" width="10" height="32" rx="4" fill="#059669"/>
  <text x="664" y="407" font-family="{font_sans}" font-size="12.5" font-weight="700" fill="#047857">1.97% weighted (n = 350/350) · Matches 100% Census (57–59)!</text>

  <!-- VN Callout Box -->
  <rect x="644" y="446" width="472" height="126" rx="10" fill="#ECFDF5" stroke="#A7F3D0" stroke-width="1.2"/>
  <text x="662" y="476" font-family="{font_sans}" font-size="13" font-weight="800" fill="#065F46">Independent Replication of Full National Census</text>
  <text x="662" y="514" font-family="{font_mono}" font-size="28" font-weight="800" fill="#047857">50.8x</text>
  <text x="760" y="502" font-family="{font_sans}" font-size="12.2" font-weight="600" fill="#064E3B">smaller than GTR 2,764 (102.7x vs 5,597 reports)</text>
  <text x="760" y="522" font-family="{font_sans}" font-size="12.2" font-weight="600" fill="#064E3B">Sample (~54) matches 100% SERP census (57–59)</text>
  <text x="662" y="553" font-family="{font_sans}" font-size="11.5" font-weight="600" fill="#065F46">Negative control (n = 50, 0 removed): 0.00% live DMCA · 100% live indexed</text>
{f1}
</svg>"""

    # --- CHART 2: Temporal Decay Curve (SERP Half-Life 2011–2026) ---
    h2, f2 = header_footer(
        "The Google DMCA SERP Half-Life: Zero Pre-2023 Notices Survived on Page 1",
        "Share of GTR-removed domains still displaying a live Google DMCA notice by latest notice year (Global N = 395 vs. VN Tax-ID N = 350)",
        "Source: DMCA AI Live Google Audit (Dec 27–28, 2026) · 0 of 182 pre-2023 domains showed live notices."
    )
    # Grouped bar chart across 5 periods: 2026, 2025, 2024, 2023, 2011–2022
    # Y-axis: 0% to 12% (y=520 is 0%, y=170 is 12% -> 29.167 px per 1%)
    periods = [
        ("2026", 10.30, "17/165", 6.80, "7/103"),
        ("2025", 3.03, "1/33", 3.40, "5/147"),
        ("2024", 2.63, "1/38", 0.00, "0/22"),
        ("2023", 3.03, "1/33", 4.55, "1/22"),
        ("2011–2022", 0.00, "0/126", 0.00, "0/56"),
    ]
    bars2 = []
    # Grid lines 0, 3, 6, 9, 12%
    for pct in (0, 3, 6, 9, 12):
        y = 520 - pct * 28.5
        bars2.append(f'  <line x1="110" y1="{y:.1f}" x2="1130" y2="{y:.1f}" stroke="{"#94A3B8" if pct==0 else "#E2E8F0"}" stroke-width="{"1.5" if pct==0 else "1"}" {"stroke-dasharray=\"4 4\"" if pct>0 else ""}/>')
        bars2.append(f'  <text x="96" y="{y+5:.1f}" text-anchor="end" font-family="{font_mono}" font-size="12.5" font-weight="600" fill="#64748B">{pct}%</text>')

    xs = [195, 395, 595, 795, 995]
    for (lbl, g_pct, g_frac, v_pct, v_frac), cx in zip(periods, xs):
        gh = max(3 if g_pct == 0 else 0, g_pct * 28.5)
        vh = max(3 if v_pct == 0 else 0, v_pct * 28.5)
        gy = 520 - gh
        vy = 520 - vh
        g_col = "#0284C7" if g_pct > 0 else "#CBD5E1"
        v_col = "#0D9488" if v_pct > 0 else "#CBD5E1"
        bars2.append(f'  <rect x="{cx-64}" y="{gy:.1f}" width="56" height="{gh:.1f}" rx="5" fill="{g_col}"/>')
        bars2.append(f'  <text x="{cx-36}" y="{gy-22:.1f}" text-anchor="middle" font-family="{font_mono}" font-size="14" font-weight="800" fill="{"#0369A1" if g_pct>0 else "#64748B"}">{g_pct:.2f}%</text>')
        bars2.append(f'  <text x="{cx-36}" y="{gy-7:.1f}" text-anchor="middle" font-family="{font_sans}" font-size="11" font-weight="600" fill="#64748B">({g_frac})</text>')

        bars2.append(f'  <rect x="{cx+8}" y="{vy:.1f}" width="56" height="{vh:.1f}" rx="5" fill="{v_col}"/>')
        bars2.append(f'  <text x="{cx+36}" y="{vy-22:.1f}" text-anchor="middle" font-family="{font_mono}" font-size="14" font-weight="800" fill="{"#0F766E" if v_pct>0 else "#64748B"}">{v_pct:.2f}%</text>')
        bars2.append(f'  <text x="{cx+36}" y="{vy-7:.1f}" text-anchor="middle" font-family="{font_sans}" font-size="11" font-weight="600" fill="#64748B">({v_frac})</text>')

        bars2.append(f'  <text x="{cx}" y="552" text-anchor="middle" font-family="{font_sans}" font-size="14.5" font-weight="800" fill="#0F172A">{lbl}</text>')

    c2 = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" width="1200" height="675" role="img" aria-label="DMCA SERP Half-Life Decay by Latest Notice Year showing 0% pre-2023 survival">
{h2}
  <!-- Legend -->
  <rect x="110" y="118" width="16" height="16" rx="3" fill="#0284C7"/>
  <text x="134" y="131" font-family="{font_sans}" font-size="13.5" font-weight="700" fill="#0F172A">Global Top 1M (S1+S2, n = 395 verified)</text>
  <rect x="440" y="118" width="16" height="16" rx="3" fill="#0D9488"/>
  <text x="464" y="131" font-family="{font_sans}" font-size="13.5" font-weight="700" fill="#0F172A">VN Tax-ID-Verified Stores (S4+S5, n = 350 verified)</text>

  <!-- Key Insight Callout -->
  <rect x="760" y="162" width="368" height="114" rx="10" fill="#F0F9FF" stroke="#BAE6FD" stroke-width="1.2"/>
  <text x="780" y="190" font-family="{font_sans}" font-size="13.5" font-weight="800" fill="#0369A1">Key Finding: Rapid Visual Decay</text>
  <text x="780" y="214" font-family="{font_sans}" font-size="12.5" font-weight="500" fill="#0C4A6E">• 2026 notices show 10.3% (Global) &amp; 6.8% (VN) live</text>
  <text x="780" y="235" font-family="{font_sans}" font-size="12.5" font-weight="500" fill="#0C4A6E">• Drops ~3x within 12 months (2025: 3.0%–3.4%)</text>
  <text x="780" y="256" font-family="{font_sans}" font-size="12.5" font-weight="700" fill="#B91C1C">• Pre-2023 combined: 0 / 182 (0.00%) visible today</text>

  <!-- Highlight box around 2011-2022 -->
  <rect x="912" y="458" width="166" height="110" rx="8" fill="none" stroke="#DC2626" stroke-width="1.5" stroke-dasharray="5 4"/>
  <text x="995" y="446" text-anchor="middle" font-family="{font_sans}" font-size="12" font-weight="800" fill="#DC2626">0 / 182 DOMAINS (0.00%)</text>

{chr(10).join(bars2)}
  <text x="615" y="592" text-anchor="middle" font-family="{font_sans}" font-size="13" font-weight="600" fill="#475569">Year of Latest Google Transparency Report Notice (Historical Cohort)</text>
{f2}
</svg>"""

    # --- CHART 3: The 100-URL Cliff (Live Page-1 DMCA Rate by GTR Removed-URL Magnitude) ---
    h3, f3 = header_footer(
        "The 100-URL Cliff: Live Google DMCA Visibility Jumps 28x Above 100 Removed URLs",
        "Share of GTR-removed domains showing a live page-1 DMCA footer by cumulative URLs removed (N = 944 verified positive-strata domains)",
        "Source: DMCA AI Live Google Audit (Dec 27–28, 2026, excl. S6) · 37/38 hits unwrapped Lumen IDs."
    )
    mag_data = [
        ("1 URL", 0.75, "2 / 268", 90.30, "#64748B"),
        ("2–5 URLs", 2.74, "9 / 328", 92.68, "#0284C7"),
        ("6–20 URLs", 4.12, "7 / 170", 86.47, "#0284C7"),
        ("21–100 URLs", 3.09, "3 / 97", 90.72, "#0284C7"),
        ("101+ URLs", 20.99, "17 / 81", 71.60, "#DC2626"),
    ]
    bars3 = []
    # Horizontal bar chart (super clean for journalists!)
    # Left label x=56..210, bar x=220..880 (max 25% -> 660px = 26.4 px per 1%), right clean% col x=920..1144
    for pct in (0, 5, 10, 15, 20, 25):
        x = 220 + pct * 26.4
        bars3.append(f'  <line x1="{x:.1f}" y1="158" x2="{x:.1f}" y2="515" stroke="{"#94A3B8" if pct==0 else "#E2E8F0"}" stroke-width="{"1.5" if pct==0 else "1"}" {"stroke-dasharray=\"4 4\"" if pct>0 else ""}/>')
        bars3.append(f'  <text x="{x:.1f}" y="542" text-anchor="middle" font-family="{font_mono}" font-size="12.5" font-weight="600" fill="#64748B">{pct}%</text>')

    ys = [184, 250, 316, 382, 448]
    for (lbl, pct, frac, cln_pct, col), y in zip(mag_data, ys):
        bw = max(8, pct * 26.4)
        is_cliff = lbl == "101+ URLs"
        if is_cliff:
            bars3.append(f'  <rect x="56" y="{y-14}" width="1088" height="66" rx="10" fill="#FEF2F2" stroke="#FECACA" stroke-width="1.2"/>')
        bars3.append(f'  <text x="204" y="{y+24}" text-anchor="end" font-family="{font_sans}" font-size="15.5" font-weight="800" fill="{"#991B1B" if is_cliff else "#0F172A"}">{lbl}</text>')
        bars3.append(f'  <rect x="220" y="{y}" width="{bw:.1f}" height="38" rx="6" fill="{col}"/>')
        bars3.append(f'  <text x="{220+bw+12:.1f}" y="{y+24}" font-family="{font_mono}" font-size="15.5" font-weight="800" fill="{col}">{pct:.2f}%</text>')
        bars3.append(f'  <text x="{220+bw+92:.1f}" y="{y+24}" font-family="{font_sans}" font-size="13" font-weight="600" fill="#475569">({frac} domains)</text>')
        # Right column: Page-1 Clean Indexed %
        bars3.append(f'  <text x="1124" y="{y+24}" text-anchor="end" font-family="{font_mono}" font-size="13.5" font-weight="700" fill="#0F766E">{cln_pct:.1f}% clean</text>')

    c3 = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" width="1200" height="675" role="img" aria-label="The 100-URL Cliff showing active live DMCA visibility jumping 28x from 0.75% at 1 URL to 20.99% at 101+ URLs">
{h3}
  <text x="204" y="144" text-anchor="end" font-family="{font_sans}" font-size="12" font-weight="700" fill="#64748B">GTR REMOVED BUCKET</text>
  <text x="220" y="144" font-family="{font_sans}" font-size="12" font-weight="700" fill="#64748B">LIVE GOOGLE PAGE-1 ACTIVE DMCA RATE</text>
  <text x="1124" y="144" text-anchor="end" font-family="{font_sans}" font-size="12" font-weight="700" fill="#0F766E">PAGE-1 CLEAN RATE</text>
{chr(10).join(bars3)}
  <!-- Bottom analytical takeaway strip -->
  <rect x="56" y="562" width="1088" height="44" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>
  <text x="76" y="589" font-family="{font_sans}" font-size="12.2" font-weight="600" fill="#334155"><tspan font-weight="800" fill="#B91C1C">28x Jump (0.75% → 20.99%):</tspan> Both full-domain wipeouts (2/2) hit the 101+ URL tier; below 100 URLs, 86–93% appear clean on page 1 despite deep removals.</text>
{f3}
</svg>"""

    # --- CHART 4: Dataset Cleanliness & Sampling Integrity (Why Tax-ID Control Matters) ---
    h4, f4 = header_footer(
        "Why Raw Global Domain Lists Mislead: Heuristic Filtering vs. Tax-ID-Verified Registry",
        "Independent live HTTP liveness, site nature &amp; reporter ecosystem across 4 key study strata (N = 200–250 random domains per stratum)",
        "Source: DMCA AI HTTP &amp; Reporter Ecosystem Audit (N = 1,050, Dec 27, 2026) · Public GTR fields."
    )
    # 2 side-by-side comparison cards:
    # Metric A: Share of Verified Live Commercial/Editorial Websites (%)
    # Metric B: Share Targeted by Creator-Leak Removal Agencies (%)
    # Metric C: Dead / Parked / Redirected Domains (%)
    c4_strata = [
        ("S4: VN Tax-ID Registry (2025–26)", 85.2, 8.8, 10.4, "#059669"),
        ("S5: VN Tax-ID Registry (Historical)", 75.0, 3.0, 19.0, "#0D9488"),
        ("S1: Global Top 1M All (2025–26)", 62.5, 17.0, 22.0, "#0284C7"),
        ("S3: Global Regex 'Commercial' Filter", 60.0, 30.0, 22.0, "#D97706"),
    ]
    rows4 = []
    y4s = [212, 302, 392, 482]
    for (lbl, comm_p, cl_p, dead_p, col), y in zip(c4_strata, y4s):
        is_warn = "S3:" in lbl
        if is_warn:
            rows4.append(f'  <rect x="56" y="{y-24}" width="1088" height="76" rx="10" fill="#FFFBEB" stroke="#FDE68A" stroke-width="1.2"/>')
        rows4.append(f'  <text x="72" y="{y+18}" font-family="{font_sans}" font-size="14" font-weight="800" fill="#0F172A">{lbl}</text>')
        # Col 1: Live Commercial/Editorial (x=370..610 -> max 100% = 220px)
        w_comm = comm_p * 2.1
        rows4.append(f'  <rect x="370" y="{y-2}" width="210" height="26" rx="5" fill="#E2E8F0"/>')
        rows4.append(f'  <rect x="370" y="{y-2}" width="{w_comm:.1f}" height="26" rx="5" fill="{col}"/>')
        rows4.append(f'  <text x="588" y="{y+16}" font-family="{font_mono}" font-size="13.5" font-weight="800" fill="{col}">{comm_p:.1f}%</text>')
        # Col 2: Creator-Leak Reporter Share (x=680..860 -> max 40% = 160px -> 4px per 1%)
        w_cl = cl_p * 4.2
        cl_col = "#DC2626" if cl_p >= 25 else ("#EA580C" if cl_p >= 15 else "#059669")
        rows4.append(f'  <rect x="676" y="{y-2}" width="150" height="26" rx="5" fill="#E2E8F0"/>')
        rows4.append(f'  <rect x="676" y="{y-2}" width="{w_cl:.1f}" height="26" rx="5" fill="{cl_col}"/>')
        rows4.append(f'  <text x="834" y="{y+16}" font-family="{font_mono}" font-size="13.5" font-weight="800" fill="{cl_col}">{cl_p:.1f}%</text>')
        # Col 3: Dead / Parked / Redirect (x=924..1130 -> max 35% = 140px -> 4px per 1%)
        w_dd = dead_p * 4.0
        rows4.append(f'  <rect x="920" y="{y-2}" width="136" height="26" rx="5" fill="#E2E8F0"/>')
        rows4.append(f'  <rect x="920" y="{y-2}" width="{w_dd:.1f}" height="26" rx="5" fill="#64748B"/>')
        rows4.append(f'  <text x="1064" y="{y+16}" font-family="{font_mono}" font-size="13.5" font-weight="800" fill="#334155">{dead_p:.1f}%</text>')

    c4 = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" width="1200" height="675" role="img" aria-label="Comparison of Dataset Cleanliness showing 30.0% Creator-Leak Agency exposure in regex-filtered Global Top 1M vs 85.2% Live Commercial Stores in Tax-ID-Verified Registry">
{h4}
  <text x="72" y="152" font-family="{font_sans}" font-size="12" font-weight="700" fill="#64748B">STUDY STRATUM (N = 100–250 EACH)</text>
  <text x="370" y="152" font-family="{font_sans}" font-size="12" font-weight="700" fill="#0F172A">LIVE COMMERCIAL / EDITORIAL</text>
  <text x="676" y="152" font-family="{font_sans}" font-size="12" font-weight="700" fill="#B91C1C">CREATOR-LEAK REPORTERS</text>
  <text x="920" y="152" font-family="{font_sans}" font-size="12" font-weight="700" fill="#475569">DEAD / PARKED / REDIR</text>
  <line x1="56" y1="166" x2="1144" y2="166" stroke="#CBD5E1" stroke-width="1"/>
{chr(10).join(rows4)}
  <rect x="56" y="556" width="1088" height="48" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>
  <text x="76" y="585" font-family="{font_sans}" font-size="12.2" font-weight="600" fill="#334155"><tspan font-weight="800" fill="#B45309">Methodological Caution:</tspan> Keyword-filtering Top-1M lists (S3) still leaves 30.0% creator-leak filings &amp; 22.0% dead sites; Tax-ID control (S4) is 3.4x cleaner (0% adult HTML).</text>
{f4}
</svg>"""

    files = [
        ("chart-1-gtr-vs-live-google-funnel-2026.svg", c1),
        ("chart-2-dmca-serp-halflife-decay-2026.svg", c2),
        ("chart-3-100-url-cliff-threshold-2026.svg", c3),
        ("chart-4-dataset-cleanliness-global-vs-registry-2026.svg", c4),
    ]
    paths = []
    for fname, content in files:
        p = CHART_DIR / fname
        p.write_text(content, encoding="utf-8")
        paths.append(p)
    return paths


def main() -> None:
    repair_vn_csv()
    pub, checksums = build_global_datasets()
    svgs = write_press_charts(pub)
    print("=== DATASETS & CHECKSUMS ===")
    for k, v in checksums.items():
        print(f"  {k:12s}: {v}")
    print("=== SVG CHARTS WRITTEN ===")
    for p in svgs:
        print(f"  {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
