"""调用 /api/v1/optimize 优化真实文案"""
from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

import urllib.request
import urllib.error

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_PATH = PROJECT_ROOT / "scripts" / "output" / "survey_data" / "real_copy_raw.csv"
OUTPUT_PATH = PROJECT_ROOT / "scripts" / "output" / "survey_data" / "real_copy_optimized.csv"
API_URL = "http://localhost:8000/api/v1/optimize"


def call_optimize_api(vertical_id: str, user_text: str, max_retries: int = 3) -> dict | None:
    payload = json.dumps({
        "Vertical_Id": vertical_id,
        "User_Text": user_text,
    }).encode("utf-8")

    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as e:
            print(f"    Attempt {attempt+1} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
        except Exception as e:
            print(f"    Attempt {attempt+1} error: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
    return None


def main():
    if not INPUT_PATH.exists():
        print(f"[ERROR] {INPUT_PATH} not found")
        sys.exit(1)

    with INPUT_PATH.open("r", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)

    print(f"共 {len(rows)} 个样本待优化\n")

    results = []
    for i, row in enumerate(rows):
        sample_id = row["sample_id"]
        vertical_id = row["vertical_id"]
        vertical_name = row["vertical_name"]
        original_copy = row["original_copy"]
        title = row["product_title"][:50]

        print(f"[{i+1}/{len(rows)}] {vertical_name} | {title}...", flush=True)

        resp = call_optimize_api(vertical_id, original_copy)

        if resp is None:
            print(f"    FAILED - API 调用失败")
            results.append({**row, "optimized_copy": "", "optimization_status": "failed"})
            continue

        if resp.get("Error"):
            print(f"    FAILED - {resp['Error'][:60]}")
            results.append({**row, "optimized_copy": "", "optimization_status": "failed"})
            continue

        optimized = resp.get("Optimized_Copy", "")
        variants = resp.get("Copy_Variants", [])
        total_seconds = resp.get("Total_Seconds", 0)

        if not optimized and variants:
            optimized = variants[0].get("Optimized_Copy", "")

        status = "success" if optimized else "empty"
        print(f"    {status} ({total_seconds:.1f}s) - {optimized[:60]}...")

        results.append({**row, "optimized_copy": optimized, "optimization_status": status})
        time.sleep(2)

    success_count = sum(1 for r in results if r["optimization_status"] == "success")
    print(f"\n=== 完成: {success_count}/{len(results)} 成功 ===")

    fields = list(results[0].keys()) if results else []
    with OUTPUT_PATH.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(results)

    print(f"输出: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
