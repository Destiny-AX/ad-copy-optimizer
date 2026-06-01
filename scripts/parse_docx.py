"""解析 待优化文案.docx → real_copy_raw.csv"""
from __future__ import annotations

import csv
import re
from pathlib import Path

from docx import Document

DOCX_PATH = Path("d:/Trae_Solo_Project/copywriting_optimizer/待优化文案.docx")
OUTPUT_DIR = Path("D:/codex_project/Copywriting_optimizer/scripts/output/survey_data")
OUTPUT_PATH = OUTPUT_DIR / "real_copy_raw.csv"

VERTICAL_MAP = {
    "家居香氛": "jd_home_fragrance",
    "挂耳咖啡": "jd_drip_coffee",
    "香水香氛": "jd_perfume",
    "咖啡豆": "jd_coffee_beans",
}


def parse_docx(docx_path: Path) -> list[dict]:
    doc = Document(str(docx_path))

    items: list[dict] = []
    current_vertical = None
    current_num = 0
    current_lines: list[str] = []

    def flush():
        if current_lines and current_vertical and current_num:
            text = "\n".join(current_lines).strip()
            if len(text) >= 10:
                items.append({
                    "sample_id": f"{VERTICAL_MAP[current_vertical]}_{current_num:02d}",
                    "vertical_id": VERTICAL_MAP[current_vertical],
                    "vertical_name": current_vertical,
                    "product_id": f"manual_{current_vertical}_{current_num}",
                    "product_title": text.split("·")[0].strip()[:40] if "·" in text else text.split("\n")[0][:40],
                    "product_url": "",
                    "original_copy": text,
                    "source": "手动采集",
                })

    for p in doc.paragraphs:
        line = p.text.strip()
        if not line:
            continue

        # 垂类标题（数字+冒号+名称+垂类）
        section_match = re.match(r"^[一二三四五六七八九十]：(.+)垂类\s*$", line)
        if section_match:
            remainder = section_match.group(1)
            for vname in VERTICAL_MAP:
                if vname in remainder:
                    flush()
                    current_vertical = vname
                    current_num = 0
                    current_lines = []
                    break
            continue

        # 序号行
        m = re.match(r"^(\d+)\.?\s*$", line)
        if m:
            flush()
            current_num = int(m.group(1))
            current_lines = []
            continue

        if current_vertical:
            current_lines.append(line)

    flush()
    return items


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    items = parse_docx(DOCX_PATH)

    print(f"解析完成，共 {len(items)} 条文案:\n")
    for item in items:
        print(f"  [{item['sample_id']}] {item['vertical_name']} ({len(item['original_copy'])}字)")
        print(f"       {item['original_copy'][:80]}...")
        print()

    fields = ["sample_id", "vertical_id", "vertical_name", "product_id", "product_title", "product_url", "original_copy", "source"]
    with OUTPUT_PATH.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(items)

    print(f"输出: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()