"""生成盲测问卷 CSV - 问卷星可直接导入"""
from __future__ import annotations

import csv
import random
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path("D:/codex_project/Copywriting_optimizer")
INPUT_PATH = PROJECT_ROOT / "scripts" / "output" / "survey_data" / "real_copy_optimized.csv"
OUTPUT_FULL = PROJECT_ROOT / "scripts" / "output" / "survey_data" / "盲测问卷_v2.csv"
OUTPUT_WJX = PROJECT_ROOT / "scripts" / "output" / "survey_data" / "问卷星导入_v2.csv"

random.seed(42)


def main():
    df = pd.read_csv(INPUT_PATH, dtype=str)
    success = df[df["optimization_status"] == "success"].copy()
    print(f"有效样本: {len(success)}/{len(df)}")

    if len(success) == 0:
        print("[ERROR] 无有效样本")
        return

    # 生成完整版问卷
    full_rows = []
    wjx_rows = []

    for i, (_, row) in enumerate(success.iterrows(), 1):
        original = str(row["original_copy"]).strip()
        optimized = str(row["optimized_copy"]).strip()
        vertical = str(row["vertical_name"])
        title = str(row["product_title"])[:40]

        # 随机决定 A/B 顺序
        if random.random() < 0.5:
            copy_a, copy_b = original, optimized
            label_a, label_b = "原文案", "优化文案"
        else:
            copy_a, copy_b = optimized, original
            label_a, label_b = "优化文案", "原文案"

        full_rows.append({
            "题号": i,
            "垂类": vertical,
            "商品": title,
            "文案A": copy_a,
            "文案B": copy_b,
            "A实际标签": label_a,
            "B实际标签": label_b,
            "Q1_A购买意愿": "",
            "Q1_B购买意愿": "",
            "Q2_A信任感": "",
            "Q2_B信任感": "",
            "Q3_A传播意愿": "",
            "Q3_B传播意愿": "",
            "Q4整体偏好": "",
            "Q5偏好原因": "",
        })

        wjx_rows.append({
            "题号": i,
            "垂类": vertical,
            "文案A": copy_a,
            "文案B": copy_b,
            "Q1_A购买意愿_1非常不愿意_5非常愿意": "",
            "Q1_B购买意愿_1非常不愿意_5非常愿意": "",
            "Q2_A信任感_1完全不信任_5非常信任": "",
            "Q2_B信任感_1完全不信任_5非常信任": "",
            "Q3_A传播意愿_1完全不会_5非常愿意": "",
            "Q3_B传播意愿_1完全不会_5非常愿意": "",
            "Q4整体偏好_A或B": "",
            "Q5偏好原因_开放题": "",
        })

    # 写入完整版
    with OUTPUT_FULL.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(full_rows[0].keys()))
        w.writeheader()
        w.writerows(full_rows)

    # 写入问卷星格式
    with OUTPUT_WJX.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(wjx_rows[0].keys()))
        w.writeheader()
        w.writerows(wjx_rows)

    print(f"\n完整版: {OUTPUT_FULL}")
    print(f"问卷星版: {OUTPUT_WJX}")

    # 统计
    for vid in success["vertical_name"].unique():
        c = len(success[success["vertical_name"] == vid])
        print(f"  {vid}: {c} 题")


if __name__ == "__main__":
    main()
