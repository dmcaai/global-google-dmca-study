#!/usr/bin/env python3
"""Stage 8: Scientific Stratified Ground-Truth Double-Check Audit (Global 1M + VN MOIT).

Answers the core empirical question journalists ask:
  "Being named in Google Transparency Report (or even having historical urls_removed > 0)
   does NOT prove a website is currently delisted on live Google Search. What is the
   real, live ground-truth status today?"

Sampling Design (deterministic seed=20261227, zero selection bias within strata):
  - S1_GLOBAL_REMOVED_2025_2026 (N=200): Random from ALL Top-1M domains with urls_removed > 0 & latest >= 2025-01-01
  - S2_GLOBAL_REMOVED_HISTORICAL (N=200): Random from ALL Top-1M domains with urls_removed > 0 & latest < 2025-01-01
  - S3_GLOBAL_COMMERCIAL_FILTERED (N=200): Random from filtered commercial-candidate 2025-2026 cohort (excl. S1)
  - S4_VN_MOIT_REMOVED_2025_2026 (N=250): Random from ALL Tax-ID-verified VN MOIT domains with urls_removed > 0 (2025-2026)
  - S5_VN_MOIT_REMOVED_HISTORICAL (N=100): Random from ALL Tax-ID-verified VN MOIT domains with urls_removed > 0 (2011-2024)
  - S6_CONTROL_ZERO_REMOVED (N=100): Negative control (50 Global + 50 VN MOIT) where GTR reports exist but urls_removed == 0

Two-Phase Verification:
  - Phase 1 (HTTP + Honest Site Classification): DNS, HTTP/HTTPS liveness, redirect/parked/noindex,
    and independent HTML content classification vs reporter-ecosystem tagging.
  - Phase 2 (Live Google Search Double-Check): Production-safe sequential calls to local authorized
    DMCA AI Warm SERP Pool (http://127.0.0.1:8788/v1/serp-check), strictly yielding whenever
    healthy_workers < 2 so live dmcaai.com users always keep priority. Strictly passive on CAPTCHA.

Privacy & Ethics:
  - Raw row results stay private in local `outputs/ground_truth_audit_2026_12/results.jsonl`.
  - Public `aggregate_summary.json` contains ZERO third-party domain names, company names, or tax codes.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import csv
import json
import math
import os
import random
import re
import socket
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "outputs"
AUDIT_DIR = OUT_DIR / "ground_truth_audit_2026_12"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

MANIFEST_PATH = AUDIT_DIR / "sample_manifest.json"
HTTP_CACHE_PATH = AUDIT_DIR / "http_audit.jsonl"
SERP_RESULTS_PATH = AUDIT_DIR / "serp_results.jsonl"
AGGREGATE_PATH = AUDIT_DIR / "aggregate_summary.json"
SECRET_FILE = BASE_DIR / ".serp_node_secret"

SERP_BASE_URL = os.environ.get("SERP_POOL_URL", "http://127.0.0.1:8788")
SEED = 20261227

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# --- Independent Reporter-Ecosystem Classifier (from public GTR Reporting Organization field) ---
CREATOR_LEAK_REPORTERS = {
    "remove your media llc",
    "bruqi oü",
    "bruqi ou",
    "marefeat ltd",
    "leak cleaner",
    "removelabs",
    "rulta ou",
    "rulta oü",
    "ceartas dmca",
    "leak remover oü",
    "leak remover ou",
    "jvid",
    "leakid",
    "fanlock, llc",
    "takedown czar",
    "erasa.ai",
    "branditscan",
    "cammodels protection",
    "dmcaforce",
    "cleaner",
    "copyrightshark",
    "takedowns.ai",
    "onlyguard",
    "fansafe",
}

BRAND_PROTECTION_REPORTERS = {
    "redpoints solutions s.l.",
    "marq vision inc.",
    "marketly llc",
    "phishguard",
    "traqeer",
    "corsearch",
    "pointer brand protection",
    "markscan digital ip private limited",
    "incopro",
    "opsec security",
    "bolster",
    "netcraft",
    "tracer",
    "brandshield",
}

ENTERTAINMENT_ANTIPIRACY_REPORTERS = {
    "muso tnt ltd",
    "remove your content",
    "link-busters.com",
    "aiplex software pvt ltd",
    "vobile",
    "entura international ltd",
    "friend mts",
    "nagra",
    "web sheriff",
    "riaa",
    "ifpi",
    "mpaa",
    "mpa",
    "bpi",
    "audiovisual anti-piracy alliance",
    "ace",
    "北京爱奇艺科技有限公司",
    "tencent",
    "netflix",
    "disney",
    "warner bros",
    "sony music",
    "universal music",
}

MEGA_PLATFORMS = {
    "google.com", "youtube.com", "facebook.com", "instagram.com", "twitter.com", "x.com",
    "tiktok.com", "reddit.com", "pinterest.com", "linkedin.com", "tumblr.com", "vk.com",
    "ok.ru", "telegram.org", "t.me", "discord.com", "github.com", "gitlab.com",
    "blogspot.com", "wordpress.com", "medium.com", "quora.com", "scribd.com", "slideshare.net",
    "vimeo.com", "dailymotion.com", "twitch.tv", "soundcloud.com", "spotify.com", "apple.com",
    "amazon.com", "ebay.com", "etsy.com", "aliexpress.com", "alibaba.com", "walmart.com",
    "wikipedia.org", "archive.org", "dropbox.com", "mega.nz", "mediafire.com", "imgur.com",
    "flickr.com", "deviantart.com", "behance.net", "dribbble.com", "issuu.com", "goodreads.com",
    "imdb.com", "fandom.com", "shopify.com", "myshopify.com", "squarespace.com", "canva.com",
    "patreon.com", "onlyfans.com", "shopee.vn", "lazada.vn", "tiki.vn", "sendo.vn",
}

# --- HTML Content Classifiers (independent of GTR reporter names!) ---
PARKED_PATTERNS = re.compile(
    r"(domain is for sale|buy this domain|this domain may be for sale|sedoparking|"
    r"dan\.com|afternic|godaddy\.com/domainsearch|hugedomains|parkingcrew|bodis\.com|"
    r"domain parked|cgi-sys/defaultwebpage\.cgi|account suspended|future home of something|"
    r"this account has been suspended|namecheap parking|expired domain)",
    re.I,
)

ADULT_HTML_PATTERNS = re.compile(
    r"(\bporn\b|\bxxx\b|\bnsfw\b|\bhentai\b|\bxvideos\b|\bpornhub\b|\bcamgirl|\bescort\b|"
    r"\bonlyfans leak|\bleaked nudes|\berotic\b|\badult videos?\b|\b18\+ only\b|"
    r"\bsex video|\bjavhd\b|\bfapello|\bchaturbate|\bstripchat|\bsexy girls\b)",
    re.I,
)

PIRACY_HTML_PATTERNS = re.compile(
    r"(\bfree download crack|\bkeygen\b|\bnulled\b|\bwarez\b|\bwatch movies online free|"
    r"\bdownload torrent|\bmagnet:\?xt=|\bmod apk\b|\bapk mod\b|\bfree pdf download|"
    r"\bread manga online free|\bwatch anime online free|\b123movies|\bputlocker|"
    r"\biptv playlist|\bphim mới\b|\bphim hay\b|\btruyện full\b|\bfile hosting)",
    re.I,
)

UGC_FORUM_HTML_PATTERNS = re.compile(
    r"(xenforo|vbulletin|discourse-application|phpbb|mybb|invision community|"
    r"imageboard|pastebin|file sharing|upload files|community forum|discussion board|"
    r"subreddit|wiki powered by mediawiki)",
    re.I,
)

NOINDEX_RE = re.compile(
    r'<meta[^>]+name=["\'](?:robots|googlebot)["\'][^>]+content=["\'][^"\']*noindex',
    re.I,
)
TITLE_RE = re.compile(r"<title[^>]*>([\s\S]*?)</title>", re.I)
META_DESC_RE = re.compile(
    r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']{1,400})["\']',
    re.I,
)


def load_secret() -> str:
    env_val = (os.environ.get("SERP_NODE_SECRET") or "").strip()
    if env_val:
        return env_val
    if SECRET_FILE.exists():
        return SECRET_FILE.read_text(encoding="utf-8").strip()
    return ""


def normalize_root(host: str) -> str:
    h = (host or "").strip().lower().rstrip(".")
    if h.startswith("www."):
        h = h[4:]
    return h


def classify_reporter_ecosystem(org: str) -> str:
    lo = (org or "").strip().lower()
    if not lo:
        return "UNSPECIFIED"
    if lo in CREATOR_LEAK_REPORTERS or any(
        k in lo for k in ("leak", "onlyfans", "rulta", "ceartas", "bruqi", "remove your media", "fanlock", "takedown czar")
    ):
        return "CREATOR_LEAK_AGENCY"
    if lo in BRAND_PROTECTION_REPORTERS or any(
        k in lo for k in ("redpoints", "marq vision", "brand protection", "corsearch", "phishguard", "marketly", "markscan")
    ):
        return "BRAND_PROTECTION_AGENCY"
    if lo in ENTERTAINMENT_ANTIPIRACY_REPORTERS or any(
        k in lo for k in ("muso", "vobile", "aiplex", "entura", "anti-piracy", "records", "entertainment", "pictures", "music", "studios")
    ):
        return "ENTERTAINMENT_ANTIPIRACY"
    return "OTHER_RIGHTSHOLDER_OR_DIRECT"


def wilson_ci(k: int, n: int, z: float = 1.959964) -> dict[str, float]:
    if n <= 0:
        return {"pct": 0.0, "ci95_low_pct": 0.0, "ci95_high_pct": 0.0}
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return {
        "pct": round(p * 100.0, 2),
        "ci95_low_pct": round(max(0.0, center - half) * 100.0, 2),
        "ci95_high_pct": round(min(1.0, center + half) * 100.0, 2),
    }


def build_manifest(force: bool = False) -> dict[str, Any]:
    if MANIFEST_PATH.exists() and not force:
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    rng = random.Random(SEED)

    # Load Top 1M All
    top1m_rem_2526 = []
    top1m_rem_hist = []
    top1m_zero = []
    with (OUT_DIR / "top1m_gtr_dmca_all.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            dom = normalize_root(r["domain"])
            rm = int(r["total_urls_removed"] or 0)
            dt = (r.get("latest_notice_date") or "").strip()
            rec = {
                "domain": dom,
                "universe": "GLOBAL_TOP1M",
                "hl": "en",
                "global_rank": int(r["global_rank"] or 0),
                "tld": (r.get("tld") or "").strip().lower(),
                "total_notices": int(r["total_notices"] or 0),
                "total_urls_removed": rm,
                "total_urls_pending": int(r["total_urls_pending"] or 0),
                "latest_notice_date": dt[:10],
                "latest_request_id": str(r.get("latest_request_id") or ""),
                "latest_reporting_org": (r.get("latest_reporting_org") or "").strip(),
                "reporter_ecosystem": classify_reporter_ecosystem(r.get("latest_reporting_org") or ""),
                "is_commercial_flag": r.get("is_commercial_candidate") == "1",
            }
            if rm > 0:
                if dt >= "2025-01-01":
                    top1m_rem_2526.append(rec)
                else:
                    top1m_rem_hist.append(rec)
            else:
                top1m_zero.append(rec)

    # Load Top 1M Commercial Filtered
    top1m_comm = []
    with (OUT_DIR / "top1m_gtr_dmca_commercial_2025_2026.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            dom = normalize_root(r["domain"])
            top1m_comm.append({
                "domain": dom,
                "universe": "GLOBAL_TOP1M",
                "hl": "en",
                "global_rank": int(r["global_rank"] or 0),
                "tld": (r.get("tld") or "").strip().lower(),
                "total_notices": int(r["total_notices"] or 0),
                "total_urls_removed": int(r["total_urls_removed"] or 0),
                "total_urls_pending": int(r["total_urls_pending"] or 0),
                "latest_notice_date": (r.get("latest_notice_date") or "").strip()[:10],
                "latest_request_id": str(r.get("latest_request_id") or ""),
                "latest_reporting_org": (r.get("latest_reporting_org") or "").strip(),
                "reporter_ecosystem": classify_reporter_ecosystem(r.get("latest_reporting_org") or ""),
                "is_commercial_flag": True,
            })

    # Load VN MOIT BCT
    bct_rem_2526 = []
    bct_rem_hist = []
    bct_zero = []
    with (OUT_DIR / "bct_58468_gtr_dmca_summary.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            dom = normalize_root(r["root_domain"])
            rm = int(r["total_urls_removed"] or 0)
            dt = (r.get("latest_notice_date") or "").strip()
            rec = {
                "domain": dom,
                "universe": "VN_MOIT_REGISTRY",
                "hl": "vi",
                "global_rank": 0,
                "tld": dom.rsplit(".", 1)[-1] if "." in dom else "",
                "total_notices": int(r["total_notices"] or 0),
                "total_urls_removed": rm,
                "total_urls_no_action": int(r.get("total_urls_no_action") or 0),
                "total_urls_not_in_index": int(r.get("total_urls_not_in_index") or 0),
                "total_urls_pending": int(r.get("total_urls_pending") or 0),
                "latest_notice_date": dt[:10],
                "latest_request_id": str(r.get("latest_request_id") or ""),
                "latest_reporting_org": (r.get("latest_reporting_org") or "").strip(),
                "reporter_ecosystem": classify_reporter_ecosystem(r.get("latest_reporting_org") or ""),
                "is_commercial_flag": True,
            }
            if rm > 0:
                if dt >= "2025-01-01":
                    bct_rem_2526.append(rec)
                else:
                    bct_rem_hist.append(rec)
            else:
                bct_zero.append(rec)

    def pick(pool: list[dict], n: int, stratum: str, exclude: set[str]) -> list[dict]:
        avail = [x for x in pool if x["domain"] not in exclude]
        chosen = rng.sample(avail, min(n, len(avail)))
        out = []
        for x in chosen:
            row = dict(x)
            row["stratum"] = stratum
            exclude.add(row["domain"])
            out.append(row)
        return out

    used: set[str] = set()
    s1 = pick(top1m_rem_2526, 200, "S1_GLOBAL_REMOVED_2025_2026", used)
    s2 = pick(top1m_rem_hist, 200, "S2_GLOBAL_REMOVED_HISTORICAL", used)
    s3 = pick(top1m_comm, 200, "S3_GLOBAL_COMMERCIAL_FILTERED", used)
    s4 = pick(bct_rem_2526, 250, "S4_VN_MOIT_REMOVED_2025_2026", used)
    s5 = pick(bct_rem_hist, 100, "S5_VN_MOIT_REMOVED_HISTORICAL", used)
    s6_gl = pick(top1m_zero, 50, "S6_CONTROL_GLOBAL_ZERO_REMOVED", used)
    s6_vn = pick(bct_zero, 50, "S6_CONTROL_VN_ZERO_REMOVED", used)

    # Interleave strata round-robin so even partial progress gives balanced early insight
    buckets = [s1, s2, s3, s4, s5, s6_gl, s6_vn]
    interleaved: list[dict] = []
    max_len = max(len(b) for b in buckets)
    for i in range(max_len):
        for b in buckets:
            if i < len(b):
                interleaved.append(b[i])

    gtr_stats = {}
    if (OUT_DIR / "gtr_crossjoin_stats.json").exists():
        gtr_stats = json.loads((OUT_DIR / "gtr_crossjoin_stats.json").read_text(encoding="utf-8"))

    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": SEED,
        "gtr_snapshot_meta": gtr_stats,
        "population_sizes": {
            "S1_GLOBAL_REMOVED_2025_2026": len(top1m_rem_2526),
            "S2_GLOBAL_REMOVED_HISTORICAL": len(top1m_rem_hist),
            "S3_GLOBAL_COMMERCIAL_FILTERED": len(top1m_comm),
            "S4_VN_MOIT_REMOVED_2025_2026": len(bct_rem_2526),
            "S5_VN_MOIT_REMOVED_HISTORICAL": len(bct_rem_hist),
            "S6_CONTROL_GLOBAL_ZERO_REMOVED": len(top1m_zero),
            "S6_CONTROL_VN_ZERO_REMOVED": len(bct_zero),
        },
        "sample_sizes": {
            "S1_GLOBAL_REMOVED_2025_2026": len(s1),
            "S2_GLOBAL_REMOVED_HISTORICAL": len(s2),
            "S3_GLOBAL_COMMERCIAL_FILTERED": len(s3),
            "S4_VN_MOIT_REMOVED_2025_2026": len(s4),
            "S5_VN_MOIT_REMOVED_HISTORICAL": len(s5),
            "S6_CONTROL_GLOBAL_ZERO_REMOVED": len(s6_gl),
            "S6_CONTROL_VN_ZERO_REMOVED": len(s6_vn),
        },
        "total_sample": len(interleaved),
        "items": interleaved,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[MANIFEST] Created deterministic sample: N={len(interleaved)} across 7 strata (seed={SEED})", flush=True)
    return manifest


def load_jsonl_map(path: Path) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if obj.get("domain"):
                    out[obj["domain"]] = obj
            except Exception:
                continue
    return out


def audit_one_http(item: dict[str, Any]) -> dict[str, Any]:
    dom = item["domain"]
    res: dict[str, Any] = {
        "domain": dom,
        "dns_ok": False,
        "http_status": 0,
        "http_verdict": "DNS_DEAD",
        "redirect_offsite": False,
        "has_noindex": False,
        "site_category": "DEAD_PARKED_OR_REDIRECT",
        "html_adult_signal": False,
        "html_piracy_signal": False,
        "html_ugc_signal": False,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
    }

    try:
        socket.getaddrinfo(dom, 443)
        res["dns_ok"] = True
    except Exception:
        try:
            socket.getaddrinfo("www." + dom, 443)
            res["dns_ok"] = True
        except Exception:
            return res

    sess = requests.Session()
    sess.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9,vi;q=0.8"})
    resp = None
    for scheme in ("https", "http"):
        try:
            resp = sess.get(f"{scheme}://{dom}/", timeout=9, allow_redirects=True, verify=False)
            break
        except Exception:
            continue

    if resp is None:
        res["http_verdict"] = "CONN_TIMEOUT_OR_FAIL"
        return res

    code = int(resp.status_code)
    res["http_status"] = code
    final_host = normalize_root(urlparse(resp.url).hostname or "")
    offsite = bool(final_host and final_host != dom and not final_host.endswith("." + dom))
    res["redirect_offsite"] = offsite

    x_robots = (resp.headers.get("X-Robots-Tag") or "").lower()
    raw_html = (resp.text or "")[:120000]
    res["has_noindex"] = ("noindex" in x_robots) or bool(NOINDEX_RE.search(raw_html))

    title_m = TITLE_RE.search(raw_html)
    title_txt = re.sub(r"\s+", " ", title_m.group(1)).strip()[:200] if title_m else ""
    desc_m = META_DESC_RE.search(raw_html)
    desc_txt = re.sub(r"\s+", " ", desc_m.group(1)).strip()[:300] if desc_m else ""
    inspect_blob = f"{dom} {title_txt} {desc_txt} {raw_html[:12000]}"

    is_parked = bool(PARKED_PATTERNS.search(inspect_blob))
    is_adult = bool(ADULT_HTML_PATTERNS.search(inspect_blob))
    is_piracy = bool(PIRACY_HTML_PATTERNS.search(inspect_blob))
    is_ugc = bool(UGC_FORUM_HTML_PATTERNS.search(inspect_blob)) or (dom in MEGA_PLATFORMS)

    res["html_adult_signal"] = is_adult
    res["html_piracy_signal"] = is_piracy
    res["html_ugc_signal"] = is_ugc

    if offsite:
        res["http_verdict"] = "REDIRECT_OFFSITE"
        res["site_category"] = "DEAD_PARKED_OR_REDIRECT"
    elif is_parked:
        res["http_verdict"] = "PARKED_OR_FOR_SALE"
        res["site_category"] = "DEAD_PARKED_OR_REDIRECT"
    elif 200 <= code < 300:
        res["http_verdict"] = "ALIVE_HTTP_200"
        if dom in MEGA_PLATFORMS:
            res["site_category"] = "MEGA_PLATFORM_OR_UGC"
        elif is_adult:
            res["site_category"] = "ADULT_OR_CREATOR_LEAK_HTML"
        elif is_piracy:
            res["site_category"] = "PIRACY_OR_FILEHOST_HTML"
        elif is_ugc:
            res["site_category"] = "MEGA_PLATFORM_OR_UGC"
        else:
            res["site_category"] = "COMMERCIAL_OR_EDITORIAL_LIVE"
    elif code in (401, 403, 429, 503):
        res["http_verdict"] = "ALIVE_WAF_OR_403"
        res["site_category"] = "WAF_PROTECTED_UNINSPECTED"
    else:
        res["http_verdict"] = "HTTP_ERROR_4XX_5XX"
        res["site_category"] = "DEAD_PARKED_OR_REDIRECT"

    return res


def run_phase1_http(items: list[dict[str, Any]], workers: int = 30) -> dict[str, dict[str, Any]]:
    cache = load_jsonl_map(HTTP_CACHE_PATH)
    todo = [x for x in items if x["domain"] not in cache]
    if not todo:
        print(f"[PHASE 1 HTTP] All {len(items)} domains already cached.", flush=True)
        return cache

    print(f"[PHASE 1 HTTP] Auditing {len(todo)}/{len(items)} domains ({workers} threads)...", flush=True)
    t0 = time.time()
    done = 0
    with HTTP_CACHE_PATH.open("a", encoding="utf-8") as out_f:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(audit_one_http, it): it for it in todo}
            for fut in concurrent.futures.as_completed(futs):
                rec = fut.result()
                cache[rec["domain"]] = rec
                out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                done += 1
                if done % 100 == 0 or done == len(todo):
                    out_f.flush()
                    print(f"  [HTTP] {done}/{len(todo)} done in {time.time()-t0:.1f}s", flush=True)
    return cache


def check_pool_health() -> tuple[bool, int]:
    try:
        r = requests.get(f"{SERP_BASE_URL}/health", timeout=5)
        if r.ok:
            d = r.json()
            return bool(d.get("ok")), int(d.get("healthy_workers") or 0)
    except Exception:
        pass
    return False, 0


def verify_one_serp(secret: str, domain: str, hl: str) -> dict[str, Any]:
    payload = {
        "url": f"https://{domain}/",
        "query": f"site:{domain}",
        "hl": hl,
    }
    try:
        r = requests.post(
            f"{SERP_BASE_URL}/v1/serp-check",
            headers={"Authorization": f"Bearer {secret}", "Content-Type": "application/json"},
            json=payload,
            timeout=35,
        )
        if not r.ok:
            return {"ok": False, "serp_verdict": "UNVERIFIED_ERROR", "error": f"HTTP {r.status_code}"}
        d = r.json()
        if not d.get("ok"):
            return {"ok": False, "serp_verdict": "UNVERIFIED_ERROR", "error": str(d.get("error") or "failed")}
        idx = bool(d.get("is_indexed"))
        dmca = bool(d.get("has_dmca"))
        nids = list(d.get("notice_ids") or [])
        if idx and dmca:
            verdict = "ACTIVE_DMCA_INDEXED"
        elif (not idx) and dmca:
            verdict = "ACTIVE_DMCA_FULL_WIPEOUT"
        elif (not idx) and (not dmca):
            verdict = "DEINDEXED_NO_NOTICE"
        else:
            verdict = "CLEAN_INDEXED_PAGE1"
        return {
            "ok": True,
            "is_indexed": idx,
            "has_dmca": dmca,
            "live_notice_ids": nids,
            "serp_verdict": verdict,
            "elapsed_ms": int(d.get("elapsed_ms") or 0),
        }
    except Exception as exc:
        return {"ok": False, "serp_verdict": "UNVERIFIED_ERROR", "error": str(exc)[:140]}


def compile_aggregate(manifest: dict[str, Any], http_map: dict[str, dict], serp_map: dict[str, dict]) -> dict[str, Any]:
    by_stratum: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for it in manifest["items"]:
        dom = it["domain"]
        h = http_map.get(dom)
        s = serp_map.get(dom)
        if not s:
            continue
        merged = dict(it)
        if h:
            merged.update({
                "http_verdict": h.get("http_verdict"),
                "site_category": h.get("site_category"),
                "has_noindex": h.get("has_noindex"),
                "html_adult_signal": h.get("html_adult_signal"),
                "html_piracy_signal": h.get("html_piracy_signal"),
                "html_ugc_signal": h.get("html_ugc_signal"),
            })
        merged.update({
            "serp_ok": s.get("ok"),
            "serp_verdict": s.get("serp_verdict"),
            "is_indexed": s.get("is_indexed"),
            "has_dmca": s.get("has_dmca"),
            "live_notice_count": len(s.get("live_notice_ids") or []),
            "matched_latest_gtr_notice": bool(
                it.get("latest_request_id") and str(it["latest_request_id"]) in (s.get("live_notice_ids") or [])
            ),
        })
        by_stratum[it["stratum"]].append(merged)

    strata_summary: dict[str, Any] = {}
    for st_name, rows in sorted(by_stratum.items()):
        verified = [r for r in rows if r.get("serp_ok")]
        n_v = len(verified)
        serp_counts = collections.Counter(r["serp_verdict"] for r in verified)
        http_counts = collections.Counter(r.get("http_verdict") or "UNKNOWN" for r in rows)
        cat_counts = collections.Counter(r.get("site_category") or "UNKNOWN" for r in rows)
        rep_counts = collections.Counter(r.get("reporter_ecosystem") or "UNKNOWN" for r in rows)

        active_dmca = serp_counts["ACTIVE_DMCA_INDEXED"] + serp_counts["ACTIVE_DMCA_FULL_WIPEOUT"]
        full_wipeout = serp_counts["ACTIVE_DMCA_FULL_WIPEOUT"]
        deindexed_total = serp_counts["ACTIVE_DMCA_FULL_WIPEOUT"] + serp_counts["DEINDEXED_NO_NOTICE"]
        clean_p1 = serp_counts["CLEAN_INDEXED_PAGE1"]

        # Subset: ONLY HTTP-live websites (ALIVE_HTTP_200 + ALIVE_WAF_OR_403) that were SERP-verified
        live_verified = [r for r in verified if r.get("http_verdict") in ("ALIVE_HTTP_200", "ALIVE_WAF_OR_403")]
        lv_active = sum(1 for r in live_verified if r["serp_verdict"] in ("ACTIVE_DMCA_INDEXED", "ACTIVE_DMCA_FULL_WIPEOUT"))
        lv_clean = sum(1 for r in live_verified if r["serp_verdict"] == "CLEAN_INDEXED_PAGE1")
        lv_deidx = sum(1 for r in live_verified if not r.get("is_indexed"))

        strata_summary[st_name] = {
            "population_size": manifest["population_sizes"].get(st_name, 0),
            "target_sample": manifest["sample_sizes"].get(st_name, 0),
            "attempted": len(rows),
            "serp_verified_n": n_v,
            "serp_errors": len(rows) - n_v,
            "serp_verdict_counts": dict(serp_counts),
            "active_dmca_page1_rate": wilson_ci(active_dmca, n_v),
            "full_wipeout_dmca_rate": wilson_ci(full_wipeout, n_v),
            "total_deindexed_rate": wilson_ci(deindexed_total, n_v),
            "clean_indexed_page1_rate": wilson_ci(clean_p1, n_v),
            "http_live_subset": {
                "n": len(live_verified),
                "active_dmca_page1": wilson_ci(lv_active, len(live_verified)),
                "clean_indexed_page1": wilson_ci(lv_clean, len(live_verified)),
                "deindexed": wilson_ci(lv_deidx, len(live_verified)),
            },
            "http_verdict_counts": dict(http_counts),
            "site_category_counts": dict(cat_counts),
            "reporter_ecosystem_counts": dict(rep_counts),
            "commercial_or_editorial_live_share": wilson_ci(cat_counts["COMMERCIAL_OR_EDITORIAL_LIVE"], len(rows)),
            "adult_or_creator_leak_html_share": wilson_ci(cat_counts["ADULT_OR_CREATOR_LEAK_HTML"], len(rows)),
            "creator_leak_reporter_share": wilson_ci(rep_counts["CREATOR_LEAK_AGENCY"], len(rows)),
        }

    # Combine S1+S2 (weighted by true population sizes 59,855 vs 37,888!) and S4+S5 (705 vs 2,059!)
    def pop_weighted_rate(s_a: str, s_b: str, field: str) -> dict[str, Any] | None:
        if s_a not in strata_summary or s_b not in strata_summary:
            return None
        a, b = strata_summary[s_a], strata_summary[s_b]
        if a["serp_verified_n"] == 0 or b["serp_verified_n"] == 0:
            return None
        pa, pb = a["population_size"], b["population_size"]
        tot_p = pa + pb
        if tot_p <= 0:
            return None
        wa, wb = pa / tot_p, pb / tot_p
        ra = a[field]["pct"]
        rb = b[field]["pct"]
        return {
            "weighted_pct": round(wa * ra + wb * rb, 2),
            "stratum_a_pct": ra,
            "stratum_b_pct": rb,
            "weights": {s_a: round(wa, 4), s_b: round(wb, 4)},
        }

    agg = {
        "study_id": "dmcaai-ground-truth-gtr-vs-live-serp-audit-2026-12",
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "privacy_notice": "100% aggregated de-identified metrics. Zero individual domain names, company names, or tax codes included.",
        "seed": SEED,
        "gtr_snapshot_meta": manifest.get("gtr_snapshot_meta", {}),
        "total_target_sample": manifest["total_sample"],
        "total_serp_attempted": len(serp_map),
        "total_serp_verified_ok": sum(1 for v in serp_map.values() if v.get("ok")),
        "population_weighted_estimates": {
            "global_top1m_all_gtr_removed_97743": {
                "active_dmca_page1": pop_weighted_rate("S1_GLOBAL_REMOVED_2025_2026", "S2_GLOBAL_REMOVED_HISTORICAL", "active_dmca_page1_rate"),
                "clean_indexed_page1": pop_weighted_rate("S1_GLOBAL_REMOVED_2025_2026", "S2_GLOBAL_REMOVED_HISTORICAL", "clean_indexed_page1_rate"),
                "total_deindexed": pop_weighted_rate("S1_GLOBAL_REMOVED_2025_2026", "S2_GLOBAL_REMOVED_HISTORICAL", "total_deindexed_rate"),
            },
            "vn_moit_all_gtr_removed_2764": {
                "active_dmca_page1": pop_weighted_rate("S4_VN_MOIT_REMOVED_2025_2026", "S5_VN_MOIT_REMOVED_HISTORICAL", "active_dmca_page1_rate"),
                "clean_indexed_page1": pop_weighted_rate("S4_VN_MOIT_REMOVED_2025_2026", "S5_VN_MOIT_REMOVED_HISTORICAL", "clean_indexed_page1_rate"),
                "total_deindexed": pop_weighted_rate("S4_VN_MOIT_REMOVED_2025_2026", "S5_VN_MOIT_REMOVED_HISTORICAL", "total_deindexed_rate"),
            },
        },
        "strata": strata_summary,
    }
    AGGREGATE_PATH.write_text(json.dumps(agg, ensure_ascii=False, indent=2), encoding="utf-8")
    return agg


def run_phase2_serp(
    manifest: dict[str, Any],
    http_map: dict[str, dict],
    limit: int,
    delay_min: float,
    delay_max: float,
    min_healthy_workers: int,
) -> dict[str, dict]:
    secret = load_secret()
    if not secret:
        raise RuntimeError("Missing SERP node secret file (.serp_node_secret).")

    serp_map = load_jsonl_map(SERP_RESULTS_PATH)
    items = manifest["items"]
    if limit > 0:
        items = items[:limit]

    todo = [x for x in items if x["domain"] not in serp_map or not serp_map[x["domain"]].get("ok")]
    print(
        f"[PHASE 2 SERP] Target={len(items)} | Already verified OK={len(items)-len(todo)} | Remaining={len(todo)}",
        flush=True,
    )

    if not todo:
        compile_aggregate(manifest, http_map, serp_map)
        return serp_map

    rng = random.Random()
    done_now = 0
    consecutive_err = 0

    with SERP_RESULTS_PATH.open("a", encoding="utf-8") as out_f:
        for idx, it in enumerate(todo, 1):
            # Production courtesy guard: yield if live dmcaai.com pool is under pressure
            wait_loops = 0
            while True:
                ok_h, healthy_n = check_pool_health()
                if ok_h and healthy_n >= min_healthy_workers:
                    break
                wait_loops += 1
                print(
                    f"  [YIELD] SERP pool healthy_workers={healthy_n} (<{min_healthy_workers}) -> yielding 30s (wait #{wait_loops})...",
                    flush=True,
                )
                time.sleep(30)
                if wait_loops >= 30:
                    print("  [STOP] SERP pool stayed degraded for 15m -> exiting cleanly with checkpoint saved.", flush=True)
                    compile_aggregate(manifest, http_map, serp_map)
                    return serp_map

            dom = it["domain"]
            hl = it.get("hl") or "en"
            res = verify_one_serp(secret, dom, hl)
            row = {
                "domain": dom,
                "stratum": it["stratum"],
                "hl": hl,
                "gtr_urls_removed": it["total_urls_removed"],
                "gtr_latest_date": it["latest_notice_date"],
                "checked_at_utc": datetime.now(timezone.utc).isoformat(),
                **res,
            }
            serp_map[dom] = row
            out_f.write(json.dumps(row, ensure_ascii=False) + "\n")
            out_f.flush()
            done_now += 1

            if res.get("ok"):
                consecutive_err = 0
            else:
                consecutive_err += 1

            print(
                f"  [{idx:4d}/{len(todo)}] [{it['stratum'][:12]:12s}] "
                f"verdict={row['serp_verdict']:24s} idx={str(row.get('is_indexed')):5s} "
                f"dmca={str(row.get('has_dmca')):5s} gtr_rm={it['total_urls_removed']:>6d} "
                f"http={(http_map.get(dom) or {}).get('http_verdict','?'):16s} "
                f"ms={row.get('elapsed_ms', 0)}",
                flush=True,
            )

            if done_now % 20 == 0 or idx == len(todo):
                compile_aggregate(manifest, http_map, serp_map)

            if consecutive_err >= 5:
                print("  [PAUSE] 5 consecutive SERP errors -> sleeping 90s to protect pool...", flush=True)
                time.sleep(90)
                consecutive_err = 0
            else:
                time.sleep(rng.uniform(delay_min, delay_max))

    compile_aggregate(manifest, http_map, serp_map)
    return serp_map


def main() -> None:
    ap = argparse.ArgumentParser(description="Stratified Ground-Truth GTR vs Live Google SERP Double-Check Audit")
    ap.add_argument("--limit", type=int, default=0, help="Limit SERP checks (0 = full manifest N=1,050)")
    ap.add_argument("--http-only", action="store_true", help="Run Phase 1 HTTP/category audit only")
    ap.add_argument("--rebuild-manifest", action="store_true", help="Force regenerate deterministic sample manifest")
    ap.add_argument("--http-workers", type=int, default=30)
    ap.add_argument("--delay-min", type=float, default=2.2)
    ap.add_argument("--delay-max", type=float, default=3.4)
    ap.add_argument("--min-healthy-workers", type=int, default=2)
    args = ap.parse_args()

    manifest = build_manifest(force=args.rebuild_manifest)
    http_map = run_phase1_http(manifest["items"], workers=args.http_workers)
    if args.http_only:
        compile_aggregate(manifest, http_map, load_jsonl_map(SERP_RESULTS_PATH))
        print("[DONE] HTTP-only audit complete.", flush=True)
        return

    run_phase2_serp(
        manifest=manifest,
        http_map=http_map,
        limit=args.limit,
        delay_min=args.delay_min,
        delay_max=args.delay_max,
        min_healthy_workers=args.min_healthy_workers,
    )
    print(f"[DONE] Ground-truth audit complete. Aggregate written to {AGGREGATE_PATH}", flush=True)


if __name__ == "__main__":
    main()
