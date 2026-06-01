"""用 LLM 模拟生成真实商家原始文案（粗糙、口语化、非结构化）
然后输出为 real_copy_raw.csv，供 optimize_real_copy.py 消费
"""
from __future__ import annotations

import csv
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

PROJECT_ROOT = Path("D:/codex_project/Copywriting_optimizer")
DATA_ROOT = PROJECT_ROOT / "workspace_runtime_clean" / "data"
OUTPUT_DIR = PROJECT_ROOT / "scripts" / "output" / "survey_data"

load_dotenv(PROJECT_ROOT / ".env", override=False)

CLIENT = OpenAI(
    api_key=os.environ["KIMI_API_KEY"],
    base_url=os.environ["KIMI_BASE_URL"],
)
MODEL = os.environ.get("KIMI_MODEL", "Pro/moonshotai/Kimi-K2.6")

VERTICALS = [
    ("jd_home_fragrance", "家居香氛"),
    ("jd_drip_coffee", "挂耳咖啡"),
    ("jd_perfume", "香水香氛"),
    ("jd_coffee_beans", "咖啡豆"),
]

PROMPT_TEMPLATE = """你是一个普通的电商卖家，正在给你的商品写一段简单的产品介绍文案。

请用**真实卖家的口吻**写一段产品介绍，要求：
1. 语言自然、口语化，像真人写的，不要太完美
2. 可以带一点小毛病（偶尔重复、句式简单），但总体上通顺可读
3. 80-200 字左右
4. 只输出纯文案文本，不要任何解释、不要标题、不要 markdown

商品信息：
- 名称：{title}
- 主要卖点：{selling_points}
- 用户痛点：{pain_points}
"""


def parse_json_field(val) -> list[str]:
    if not val or val == "nan" or (hasattr(val, 'isna') and val.isna()):
        return []
    try:
        result = json.loads(val)
        if isinstance(result, list):
            return [str(item) for item in result if item]
        return [str(result)]
    except (json.JSONDecodeError, TypeError):
        return []


def load_products() -> list[dict]:
    products = []
    for vertical_id, vertical_name in VERTICALS:
        kb_path = DATA_ROOT / vertical_id / "knowledge_base.csv"
        if not kb_path.exists():
            continue
        df = pd.read_csv(kb_path, dtype=str)
        df["sales"] = pd.to_numeric(df["sales"], errors="coerce").fillna(0).astype(int)
        df = df.sort_values("sales", ascending=False)
        for _, row in df.head(5).iterrows():
            products.append({
                "vertical_id": vertical_id,
                "vertical_name": vertical_name,
                "product_id": str(row.get("product_id", "")),
                "product_title": str(row.get("product_title", "")),
                "product_url": str(row.get("product_url", "")),
                "selling_points": parse_json_field(str(row.get("Marketing_SellingPoint", ""))),
                "pain_points": parse_json_field(str(row.get("Marketing_PainPoint", ""))),
            })
    return products


def generate_copy(product: dict, retries: int = 2) -> str:
    prompt = PROMPT_TEMPLATE.format(
        title=product["product_title"],
        selling_points="、".join(product["selling_points"]) if product["selling_points"] else "无特殊说明",
        pain_points="、".join(product["pain_points"]) if product["pain_points"] else "无特殊说明",
    )

    for attempt in range(retries + 1):
        try:
            resp = CLIENT.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=400,
                extra_body={"thinking": {"type": "disabled"}},
            )
            text = resp.choices[0].message.content.strip()
            if 20 <= len(text) <= 400:
                return text
            print(f"  retry: 长度异常({len(text)})")
        except Exception as e:
            print(f"  attempt {attempt+1} failed: {e}")
            if attempt < retries:
                time.sleep(3)
    return ""


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    products = load_products()
    print(f"共 {len(products)} 个产品\n")

    results = []
    for i, p in enumerate(products):
        short_title = p["product_title"][:50]
        print(f"[{i+1}/{len(products)}] {p['vertical_name']} | {short_title}...", flush=True)

        copy_text = generate_copy(p)
        if copy_text:
            print(f"  OK ({len(copy_text)}字) - {copy_text[:60]}...")
        else:
            print(f"  FAILED")

        sample_id = f"{p['vertical_id']}_{i+1:03d}"
        results.append({
            "sample_id": sample_id,
            "vertical_id": p["vertical_id"],
            "vertical_name": p["vertical_name"],
            "product_id": p["product_id"],
            "product_title": p["product_title"],
            "product_url": p["product_url"],
            "original_copy": copy_text,
            "source": "LLM模拟",
        })
        time.sleep(1)

    success_count = sum(1 for r in results if r["original_copy"])
    print(f"\n=== 生成完成: {success_count}/{len(results)} ===")

    output_path = OUTPUT_DIR / "real_copy_raw.csv"
    fields = ["sample_id", "vertical_id", "vertical_name", "product_id", "product_title", "product_url", "original_copy", "source"]
    with output_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(results)

    print(f"输出: {output_path}")


if __name__ == "__main__":
    main()