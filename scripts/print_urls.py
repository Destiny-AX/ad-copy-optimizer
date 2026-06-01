"""打印需要打开的商品URL列表"""
from __future__ import annotations
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = PROJECT_ROOT / "workspace_runtime_clean" / "data"

VERTICALS = [
    ("jd_home_fragrance", "家居香氛"),
    ("jd_drip_coffee", "挂耳咖啡"),
    ("jd_perfume", "香水香氛"),
    ("jd_coffee_beans", "咖啡豆"),
]

per_vertical = 5
idx = 1
for vertical_id, vertical_name in VERTICALS:
    csv_path = DATA_ROOT / vertical_id / "raw_data.csv"
    if not csv_path.exists():
        continue
    df = pd.read_csv(csv_path, dtype=str)
    df["sales"] = pd.to_numeric(df["sales"], errors="coerce").fillna(0).astype(int)
    df = df.sort_values("sales", ascending=False)

    count = 0
    for _, row in df.iterrows():
        if count >= per_vertical:
            break
        url = row.get("product_url", "")
        if not url or pd.isna(url):
            continue
        title = str(row.get("product_title", ""))
        print(f"[{idx:2d}] {vertical_name} | {title[:55]}")
        print(f"     {url}")
        count += 1
        idx += 1
