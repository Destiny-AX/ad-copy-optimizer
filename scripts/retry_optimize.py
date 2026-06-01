"""重试失败的优化样本"""
import pandas as pd
import json
import time
import urllib.request
import urllib.error
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_PATH = PROJECT_ROOT / "scripts" / "output" / "survey_data" / "real_copy_optimized.csv"
API_URL = "http://localhost:8000/api/v1/optimize"

df = pd.read_csv(INPUT_PATH, dtype=str)
failed = df[df["optimization_status"] == "failed"]
print(f"Total: {len(df)}, Success: {len(df[df['optimization_status']=='success'])}, Failed: {len(failed)}")

if len(failed) == 0:
    print("No failed samples to retry")
    exit(0)

print(f"\nRetrying {len(failed)} failed samples...\n")

for idx, row in failed.iterrows():
    sample_id = row["sample_id"]
    vertical_id = row["vertical_id"]
    original_copy = row["original_copy"]
    title = row["product_title"][:50]

    print(f"[{sample_id}] {title}...", flush=True)

    payload = json.dumps({
        "Vertical_Id": vertical_id,
        "User_Text": original_copy,
    }).encode("utf-8")

    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    success = False
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                if result.get("Error"):
                    print(f"  Attempt {attempt+1}: API error - {result['Error'][:60]}")
                    continue

                optimized = result.get("Optimized_Copy", "")
                variants = result.get("Copy_Variants", [])
                if not optimized and variants:
                    optimized = variants[0].get("Optimized_Copy", "")

                if optimized:
                    df.at[idx, "optimized_copy"] = optimized
                    df.at[idx, "optimization_status"] = "success"
                    print(f"  OK ({result.get('Total_Seconds', 0):.1f}s) - {optimized[:60]}...")
                    success = True
                    break
                else:
                    print(f"  Attempt {attempt+1}: empty result")
        except Exception as e:
            print(f"  Attempt {attempt+1}: {str(e)[:60]}")

        if attempt < 2:
            time.sleep(5)

    if not success:
        print(f"  Still failed after 3 retries")

    time.sleep(3)

success_count = len(df[df["optimization_status"] == "success"])
print(f"\n=== After retry: {success_count}/{len(df)} success ===")

df.to_csv(INPUT_PATH, index=False, encoding="utf-8-sig")
print(f"Updated: {INPUT_PATH}")
