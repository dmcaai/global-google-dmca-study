#!/usr/bin/env python3
"""Zero-dependency verifier for dataset SHA-256 checksums and mutually exclusive probability invariants."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def verify_dir(data_dir: Path) -> None:
    sums_file = data_dir / "SHA256SUMS.txt"
    assert sums_file.exists(), f"Missing {sums_file}"
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        expected_sha, filename = line.split(None, 1)
        target = data_dir / filename.strip()
        assert target.exists(), f"Missing file referenced in SHA256SUMS.txt: {target}"
        actual_sha = hashlib.sha256(target.read_bytes()).hexdigest()
        assert actual_sha == expected_sha, f"SHA-256 mismatch for {target}: expected {expected_sha}, got {actual_sha}"
        print(f"OK [SHA-256] {target.relative_to(ROOT)} -> {actual_sha}")


def verify_invariants(summary_path: Path) -> None:
    data = json.loads(summary_path.read_text(encoding="utf-8"))
    gt = data["ground_truth_live_serp_audit"]
    assert gt["verified_ok_n"] == 1044
    assert gt["target_sample_n"] == 1050
    for key in ("population_weighted_global_top1m_97743", "population_weighted_vn_moit_2764"):
        probs = gt[key]["mutually_exclusive_pct_sum_100"]
        total = round(sum(probs.values()), 2)
        assert abs(total - 100.0) <= 0.02, f"{key} sum != 100.00% ({total}%)"
        print(f"OK [100.00% MUTUALLY EXCLUSIVE] {key} = {total:.2f}%")
    controls = gt["validation_controls"]
    assert controls["negative_control_total_verified"] == 100
    assert controls["negative_control_active_dmca"] == 0
    assert controls["with_unwrapped_lumen_notice_ids"] == 37
    assert controls["total_active_dmca_detected"] == 38
    print("OK [CONTROLS] Negative control = 0/100 (0.00%); Lumen HTTP 302 unwrap = 37/38 (97.37%)")


if __name__ == "__main__":
    verify_dir(ROOT / "data" / "2026-12")
    verify_dir(ROOT / "data" / "latest")
    verify_invariants(ROOT / "data" / "2026-12" / "global-google-dmca-study-2026-summary.json")
    print("\nALL DATASET INTEGRITY CHECKS PASSED.")
