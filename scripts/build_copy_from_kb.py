"""构建真实商家营销文案基线 v2

优先使用 knowledge_base.csv 中已有的详情页富化文案，
不足部分用结构化信息（卖点+痛点+用户评价）组合。
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = PROJECT_ROOT / "workspace_runtime_clean" / "data"
OUTPUT_DIR = PROJECT_ROOT / "scripts" / "output" / "survey_data"

VERTICALS = [
    ("jd_home_fragrance", "家居香氛"),
    ("jd_drip_coffee", "挂耳咖啡"),
    ("jd_perfume", "香水香氛"),
    ("jd_coffee_beans", "咖啡豆"),
]


def parse_json_field(val: str) -> list[str]:
    if not val or val == "nan" or pd.isna(val):
        return []
    try:
        result = json.loads(val)
        if isinstance(result, list):
            return [str(item) for item in result if item]
        return [str(result)]
    except (json.JSONDecodeError, TypeError):
        return []


def extract_marketing_from_detail(detail_text: str) -> str | None:
    if "详情页可见文案" not in detail_text:
        return None

    idx = detail_text.find("详情页可见文案")
    after = detail_text[idx:]

    img_idx = after.find("商品图识别文案")
    if img_idx > 0:
        after = after[:img_idx]

    lines = after.splitlines()
    cleaned = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line in {"详情页可见文案：", "详情页可见文案"}:
            continue
        if len(line) < 4:
            continue
        if re.fullmatch(r"[-+0-9.:/ ]+", line):
            continue
        cleaned.append(line)

    if len(cleaned) < 3:
        return None

    return "\n".join(cleaned[:20])


def build_copy_from_structured(row: pd.Series) -> str:
    parts = []

    title = str(row.get("product_title", ""))
    if title and title != "nan":
        parts.append(title)

    selling_points = parse_json_field(str(row.get("Marketing_SellingPoint", "")))
    if selling_points:
        parts.append("核心卖点：" + "、".join(selling_points[:5]))

    pain_points = parse_json_field(str(row.get("Marketing_PainPoint", "")))
    if pain_points:
        parts.append("解决痛点：" + "、".join(pain_points[:3]))

    emotions = parse_json_field(str(row.get("Marketing_Emotion", "")))
    if emotions:
        parts.append("情感体验：" + "、".join(emotions[:3]))

    ingredients = parse_json_field(str(row.get("Ingredient_Fact", "")))
    if ingredients:
        parts.append("产品成分/工艺：" + "、".join(ingredients[:3]))

    original_quote = str(row.get("Original_Quote", ""))
    if original_quote and original_quote != "nan" and len(original_quote) > 5:
        parts.append(f"用户评价：{original_quote}")

    return "\n".join(parts)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    all_results: list[dict] = []

    for vertical_id, vertical_name in VERTICALS:
        kb_path = DATA_ROOT / vertical_id / "knowledge_base.csv"
        if not kb_path.exists():
            print(f"[WARN] {kb_path} not found")
            continue

        df = pd.read_csv(kb_path, dtype=str)
        df["sales"] = pd.to_numeric(df["sales"], errors="coerce").fillna(0).astype(int)
        df = df.sort_values("sales", ascending=False)

        enriched_count = 0
        structured_count = 0
        count = 0

        for _, row in df.iterrows():
            if count >= 5:
                break

            product_id = str(row.get("product_id", ""))
            product_title = str(row.get("product_title", ""))
            product_url = str(row.get("product_url", ""))
            detail_text = str(row.get("detail_text", ""))

            marketing_copy = extract_marketing_from_detail(detail_text)
            source = "详情页富化"

            if not marketing_copy:
                marketing_copy = build_copy_from_structured(row)
                source = "结构化组合"
                structured_count += 1
            else:
                enriched_count += 1

            if len(marketing_copy) < 20:
                continue

            sample_id = f"{vertical_id}_{count+1:03d}"
            all_results.append({
                "sample_id": sample_id,
                "vertical_id": vertical_id,
                "vertical_name": vertical_name,
                "product_id": product_id,
                "product_title": product_title,
                "product_url": product_url,
                "original_copy": marketing_copy,
                "source": source,
            })
            count += 1
            print(f"  [{count}] {product_title[:50]} [{source}]")
            print(f"       长度: {len(marketing_copy)} 字")

        print(f"  => {count}/5 (富化:{enriched_count}, 组合:{structured_count})\n")

    if not all_results:
        print("[ERROR] 未生成任何样本")
        sys.exit(1)

    output_path = OUTPUT_DIR / "real_copy_raw.csv"
    fields = ["sample_id", "vertical_id", "vertical_name", "product_id", "product_title", "product_url", "original_copy", "source"]
    with output_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(all_results)

    print(f"=== 完成: {len(all_results)} 个样本 ===")
    print(f"输出: {output_path}")
    for vid, vname in VERTICALS:
        c = sum(1 for r in all_results if r["vertical_id"] == vid)
        e = sum(1 for r in all_results if r["vertical_id"] == vid and r["source"] == "详情页富化")
        s = sum(1 for r in all_results if r["vertical_id"] == vid and r["source"] == "结构化组合")
        print(f"  {vname}: {c} (富化:{e}, 组合:{s})")


if __name__ == "__main__":
    main()
