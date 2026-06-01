"""生成混合问卷：5条品牌官方文案 + 5条粗糙模拟文案"""
from __future__ import annotations

import csv
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

PROJECT = Path("D:/codex_project/Copywriting_optimizer")
load_dotenv(PROJECT / ".env", override=False)

CLIENT = OpenAI(api_key=os.environ["KIMI_API_KEY"], base_url=os.environ["KIMI_BASE_URL"])
MODEL = os.environ.get("KIMI_MODEL", "deepseek-ai/DeepSeek-V4-Flash")

RAW_PATH = PROJECT / "scripts" / "output" / "survey_data" / "mixed_copy_raw.csv"
OPT_PATH = PROJECT / "scripts" / "output" / "survey_data" / "mixed_copy_optimized.csv"
WJX_PATH = PROJECT / "scripts" / "output" / "survey_data" / "问卷星导入_混合.csv"
FULL_PATH = PROJECT / "scripts" / "output" / "survey_data" / "盲测问卷_混合.csv"

# 5条品牌官方文案（来自用户docx）
BRAND_COPY = [
    {
        "sample_id": "brand_home_01",
        "vertical_id": "jd_home_fragrance",
        "vertical_name": "家居香氛",
        "product_title": "Jo Malone 香氛蜡烛",
        "original_copy": "英伦香氛大师JoMalone祖·玛珑 以传统技艺纯手工打造400种烛芯 匠心呈现香氛蜡烛系列 于家中每处点亮专属温暖时刻烛光随香摇曳 随时随刻沉浸柔软舒心的氛围",
    },
    {
        "sample_id": "brand_drip_01",
        "vertical_id": "jd_drip_coffee",
        "vertical_name": "挂耳咖啡",
        "product_title": "瑞幸挂耳咖啡",
        "original_copy": "深度烘焙·带来醇厚滋味 瑞幸专业团队定制烘焙曲线,激发浓郁香气 猫猫从不心急,因为精心烘焙的时间 会给出美味的答案",
    },
    {
        "sample_id": "brand_perfume_01",
        "vertical_id": "jd_perfume",
        "vertical_name": "香水香氛",
        "product_title": "Jo Malone 随行香薰",
        "original_copy": "将挚爱香氛化作精巧易携的随行饰品 无论何处,都能让你置身迷人香气之中 随时随地打造芬芳满溢的惬意空间。",
    },
    {
        "sample_id": "brand_beans_01",
        "vertical_id": "jd_coffee_beans",
        "vertical_name": "咖啡豆",
        "product_title": "星巴克咖啡豆",
        "original_copy": "我们只采购生长在高海拔种植地正处枝繁叶茂的优质咖啡樱,熟透且品相良好。并依据大小、色泽和饱满度等标准 一遍又一遍筛选。每批咖啡在获批前,都会被品尝至少三次,只为让你爱上每一口星巴克咖啡的味道。",
    },
    {
        "sample_id": "brand_beans_02",
        "vertical_id": "jd_coffee_beans",
        "vertical_name": "咖啡豆",
        "product_title": "京东京造咖啡豆",
        "original_copy": "精选优质原料,精心传承工艺,精诚传递美味。90天不是数字游戏,是与氧化反应赛跑,是对新鲜的偏执承诺。从工厂到手边,京东京造,让健康美味点亮每一天。",
    },
]

ROUGH_PROMPT = """你是一位普通电商小卖家，写一段粗糙、口语化、缺乏营销技巧的{vertical}产品文案。

要求：
1. 像真实小商家自己写的，口语化、松散、没有结构感
2. 有错别字、标点混乱、句子不通顺也没关系
3. 不要任何专业营销术语，像朋友圈随手发的
4. 80-150字
5. 只输出文案内容，不要标题和解释

商品信息：{product}"""

ROUGH_PRODUCTS = [
    ("jd_home_fragrance", "家居香氛", "网易严选浴室香氛 厕所除臭"),
    ("jd_drip_coffee", "挂耳咖啡", "隅田川挂耳咖啡 意式口味"),
    ("jd_perfume", "香水香氛", "和风雨男士香水 古龙水淡香"),
    ("jd_coffee_beans", "咖啡豆", "京东京造意式金奖咖啡豆"),
    ("jd_drip_coffee", "挂耳咖啡", "瑞幸挂耳咖啡 小布偶系列"),
]


def generate_rough(vertical_id: str, vertical_name: str, product: str) -> str:
    prompt = ROUGH_PROMPT.format(vertical=vertical_name, product=product)
    try:
        resp = CLIENT.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt