"""半自动京东文案提取 - 用户手动打开页面后自动提取"""
from __future__ import annotations

import csv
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

NOISE_LINES = {
    "京东首页", "中国大陆版", "同款搜低价", "购物车", "我的订单",
    "我的京东", "企业采购", "网站导航", "手机京东", "网站无障碍",
    "进店逛逛", "关注店铺", "联系客服", "搜本店", "搜全站",
    "规格参数", "店铺", "商品详情", "售后保障", "推荐",
    "全部评价", "问大家", "全部问答", "首页", "我的",
    "客服", "手机查看", "反馈", "插件版", "收起",
    "收藏", "加入购物车", "立即购买", "颜色", "服务",
    "白条分期", "不分期", "展开全部", "更多", "精选",
}

TEXT_NOISE_SNIPPETS = (
    "进店逛逛", "精选镇店好物", "查看更多", "兄弟们",
    "plus会员", "联系客服", "搜本店", "搜全站",
    "首页", "购物车", "插件版", "手机查看", "收起",
)

MARKETING_KEYWORDS = (
    "评价", "赞不绝口", "香", "礼物", "礼盒", "持久", "高级感",
    "治愈", "放松", "清新", "花香", "果香", "海洋调", "香薰",
    "蜡烛", "送达", "热卖榜", "无理由退货", "香味", "包装", "设计",
    "精选", "品质", "口感", "醇厚", "浓郁", "回味", "烘焙",
    "手工", "匠心", "天然", "进口", "经典", "限量", "专属",
    "舒适", "优雅", "浪漫", "温暖", "柔和", "细腻", "奢华",
    "淡雅", "持久留香", "送礼", "自用", "百搭",
    "咖啡", "豆", "挂耳", "滤挂", "研磨", "现磨", "冲泡",
    "香水", "淡香", "浓香", "前调", "中调", "后调",
    "香氛", "扩香", "无火", "蜡烛", "精油",
    "适用", "适合", "推荐", "好评", "回购", "人气",
    "体验", "享受", "感受", "氛围", "格调", "仪式感",
)


def extract_marketing_lines(body_text: str, product_title: str) -> list[str]:
    lines: list[str] = []
    seen: set[str] = set()
    raw_lines = [line.strip() for line in body_text.splitlines()]
    raw_lines = [line for line in raw_lines if line]

    start_index = 0
    if product_title:
        for idx, line in enumerate(raw_lines):
            if product_title[:12] in line or line[:12] in product_title:
                start_index = max(0, idx - 4)
                break

    for line in raw_lines[start_index:]:
        normalized = " ".join(line.split())
        if not normalized or normalized in seen:
            continue
        if normalized in NOISE_LINES:
            continue
        if any(snippet in normalized for snippet in TEXT_NOISE_SNIPPETS):
            continue
        if len(normalized) < 4 or len(normalized) > 200:
            continue
        if re.fullmatch(r"[-+0-9.:/ ]+", normalized):
            continue

        informative = any(keyword in normalized for keyword in MARKETING_KEYWORDS)
        if not informative and len(normalized) < 8:
            continue

        lines.append(normalized)
        seen.add(normalized)
        if len(lines) >= 50:
            break
    return lines


def get_target_products(per_vertical: int = 5) -> list[dict]:
    all_targets = []
    for vertical_id, vertical_name in VERTICALS:
        csv_path = DATA_ROOT / vertical_id / "raw_data.csv"
        if not csv_path.exists():
            continue
        df = pd.read_csv(csv_path, dtype=str)
        df["sales"] = pd.to_numeric(df["sales"], errors="coerce").fillna(0).astype(int)
        df = df.sort_values("sales", ascending=False).head(per_vertical * 3)

        count = 0
        for _, row in df.iterrows():
            if count >= per_vertical:
                break
            url = row.get("product_url", "")
            if not url or pd.isna(url):
                continue
            all_targets.append({
                "vertical_id": vertical_id,
                "vertical_name": vertical_name,
                "product_id": str(row.get("product_id", "")),
                "product_title": str(row.get("product_title", "")),
                "product_url": str(url),
            })
            count += 1
    return all_targets


def main():
    per_vertical = 5
    targets = get_target_products(per_vertical)

    print("=" * 60)
    print("半自动京东文案提取")
    print("=" * 60)
    print(f"\n请在 Chrome 浏览器中依次打开以下 {len(targets)} 个商品页面：\n")

    for i, t in enumerate(targets, 1):
        print(f"  [{i:2d}] {t['vertical_name']} | {t['product_title'][:50]}")
        print(f"       {t['product_url']}")
        print()

    print("=" * 60)
    input("\n打开完成后按回车键继续... (确保所有页面都已加载完毕)")
    print("=" * 60)

    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9223")

    if not browser.contexts:
        print("[ERROR] 未找到浏览器上下文")
        pw.stop()
        sys.exit(1)

    context = browser.contexts[0]
    pages = context.pages
    print(f"\n检测到 {len(pages)} 个浏览器页签\n")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    all_results: list[dict] = []

    target_urls = {t["product_url"]: t for t in targets}
    matched_urls: set[str] = set()

    for page_idx, page in enumerate(pages):
        try:
            url = page.url
            if url in target_urls and url not in matched_urls:
                t = target_urls[url]
                matched_urls.add(url)
                title_short = t["product_title"][:50]
                print(f"[{len(all_results)+1}] 匹配: {title_short}")

                pt = page.title().replace("【行情 报价 价格 评测】-京东", "").strip()
                body_text = page.locator("body").inner_text(timeout=10000)
                mlines = extract_marketing_lines(body_text, pt or t["product_title"])

                if len(mlines) < 2:
                    print(f"     文案不足({len(mlines)}行)，使用页面全文前200字")
                    mlines = [line.strip() for line in body_text.splitlines() if line.strip() and len(line.strip()) > 6][:10]
                    if not mlines:
                        mlines = [body_text.strip()[:200]]

                sample_id = f"{t['vertical_id']}_{len(all_results)+1:03d}"
                all_results.append({
                    "sample_id": sample_id,
                    "vertical_id": t["vertical_id"],
                    "vertical_name": t["vertical_name"],
                    "product_id": t["product_id"],
                    "product_title": pt or t["product_title"],
                    "product_url": url,
                    "original_copy": "\n".join(mlines),
                })
                print(f"     OK: {len(mlines)} lines\n")
        except Exception as exc:
            print(f"  Page {page_idx} error: {str(exc)[:60]}\n")

    unmatched = set(target_urls.keys()) - matched_urls
    if unmatched:
        print(f"\n[WARN] {len(unmatched)} 个页面未匹配到:")
        for url in list(unmatched)[:5]:
            t = target_urls[url]
            print(f"  - {t['product_title'][:40]}")

    pw.stop()

    if not all_results:
        print("\n[ERROR] 未提取到任何文案")
        sys.exit(1)

    output_path = OUTPUT_DIR / "real_copy_raw.csv"
    fields = ["sample_id", "vertical_id", "vertical_name", "product_id", "product_title", "product_url", "original_copy"]
    with output_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(all_results)

    print(f"\n=== 完成: {len(all_results)} 个样本 ===")
    print(f"输出: {output_path}")
    for vid, vname in VERTICALS:
        c = sum(1 for r in all_results if r["vertical_id"] == vid)
        print(f"  {vname}: {c}")


if __name__ == "__main__":
    main()
