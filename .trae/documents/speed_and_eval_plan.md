# 链路速度优化 + 评测体系建设 实施计划

> **Goal:** 将文案优化链路从 ~134秒 降低到 ~70-90秒，并建立自动化+人工盲测结合的评测体系

**Architecture:** 速度优化采用渐进式方案A（并行化+prompt精简+预热），评测体系分为自动化指标层、人工盲测层、效率对比层三层递进

**Tech Stack:** Python 3.14, FastAPI, concurrent.futures, Pydantic, ChromaDB, Streamlit, SiliconFlow API (Kimi K2.6)

---

## Part 1: 链路速度优化

### Task 1.1: 并行化特征提取+图片文案提取当有图片时

**原理**：当 `payload.User_Image_URL` 存在时，`extract_features(text-only)` 和 `extract_image_copy(image)` 之间无逻辑依赖，可以并行调用，节省一次完整的 LLM 往返（约3-8秒）。

**Files:**
- Modify: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\api\main.py`

**实施**：在 `main.py` 的 `optimize()` 函数中，当 `payload.User_Image_URL` 存在时，用 `concurrent.futures.ThreadPoolExecutor` 同时发起特征提取（纯文本模式）和图片文案提取。

```python
# 在文件顶部添加 import
import concurrent.futures

# 替换 optimize() 中的 feature_parse + image_copy 区域（约 L747-L868）
# 当有图片时，并行执行 feature_parse(text-only) + image_copy
if payload.User_Image_URL:
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        feature_future = executor.submit(
            llm.extract_features,
            text=payload.User_Text,
            controlled_vocab=controlled_vocab,
            image_inputs=None,
        )
        image_copy_future = executor.submit(
            llm.extract_image_copy,
            [payload.User_Image_URL],
        )
        try:
            user_features = feature_future.result(timeout=120)
        except Exception as exc:
            LOGGER.exception("feature parse failed request_id=%s", request_id)
            return error_response(code=500, message=f"特征提取失败", request_id=request_id)
        try:
            image_copy_result = image_copy_future.result(timeout=120)
            image_copy_evidence = list(image_copy_result.Image_Copy)
            image_strategy["explicit_image_copy_success"] = bool(image_copy_evidence)
            image_strategy["evidence_source"] = "image_model" if image_copy_evidence else "none"
        except Exception as exc:
            LOGGER.warning("image copy extraction failed request_id=%s error=%s", request_id, exc)
            image_copy_evidence = []
            image_strategy["evidence_source"] = "none"
        image_strategy["explicit_image_copy_attempted"] = True
        image_strategy["feature_multimodal_used"] = True
    timings["feature_parse_seconds"] = round(time.perf_counter() - node_started_at, 3)
    timings["image_copy_extract_seconds"] = timings["feature_parse_seconds"]
else:
    # 无图片时，原有逻辑不变
    ...
```

**注意**：需要保留 `ground_features_to_visible_evidence()` 和 `decide_explicit_image_copy()` 的原有逻辑结构，仅将两次 LLM 调用的发起改为并行。同时 `image_copy_cache` 的读写逻辑需要适配。

**预期收益**：有图片场景下节省 3-8 秒（消除一个 LLM 往返的串行等待）

---

### Task 1.2: 精简 PROMPT_C 重写提示词

**原理**：当前 `rewrite_copy()` 拼装后的有效 prompt 约 1620+ 字符指令文本，其中 `_format_selling_point_preservation()` 和 `_format_multi_variant_rules()` 与 PROMPT_C 模板自身、与 `build_rewrite_style_prompt()` 产出存在信息冗余。精简后可减少 LLM 处理输入的时间。

**Files:**
- Modify: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\llm_client.py`

**实施**：

```python
# 1. 精简 _format_multi_variant_rules() (L551-L559) - 去掉与 PROMPT_C 重复的 schema 说明
@staticmethod
def _format_multi_variant_rules() -> str:
    return (
        "输出三个差异化版本：\n"
        "- conversion: 痛点→解决方案，行动导向\n"
        "- content: 场景化软植入，情感共鸣\n"
        "- short: 口语化短文案，适合信息流\n"
    )

# 2. 精简 _format_selling_point_preservation() (L521-L533) - 合并重复的保护列表
def _format_selling_point_preservation(self, preservation: SellingPointPreservation) -> str:
    parts = []
    if preservation.User_Core_SellingPoints:
        parts.append(f"必须保留的核心卖点：{'、'.join(preservation.User_Core_SellingPoints[:5])}")
    if preservation.Primary_Headline:
        parts.append(f"保留原句子：{'、'.join(preservation.Primary_Headline[:3])}")
    skip_keys = {"Primary_Headline", "User_Core_SellingPoints"}
    for label, key in _PRESERVATION_LABELS:
        if key in skip_keys:
            continue
        values = getattr(preservation, key, []) or []
        if not values:
            continue
        parts.append(f"{label}：{'、'.join(values[:5])}")
    return "。".join(parts) if parts else "无额外约束。"

# 3. 在 PROMPT_C 模板中删减与 format 函数重复的规则说明 (L53-L82)
# 保留核心禁则和输出目标，去掉已在 format 函数中说明的变体规则
PROMPT_C = """你是一个电商文案专家。基于输入信息生成优化版文案。

核心规则：
1. 优先保留 User_Core_SellingPoints 中的卖点
2. 禁止拼接上下半句生成不通顺文案
3. 禁止输出任何与输入无关的虚构功效

{User_Ingredient}
{Missing_PainPoint}
{Missing_SellingPoint}
{Missing_Emotion}
{Top3_Quotes}
原文：{User_Text}

按 JSON 格式返回，字段：Strategy_Diagnosis、Optimized_Copy、Copy_Variants
"""
```

**预期收益**：减少 prompt 长度约 30-40%，LLM 处理输入时间减少 1-3 秒

---

### Task 1.3: 预热 Embedding 模型

**原理**：ChromaDB 的 `DefaultEmbeddingFunction()` 在首次 `query_similar()` 时才加载 SentenceTransformer 模型（`all-MiniLM-L6-v2`），产生 200-500ms 冷启动延迟。在应用启动时预加载可消除此延迟。

**Files:**
- Modify: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\api\main.py`

**实施**：在 FastAPI 的 `lifespan` 或 `startup` 事件中触发一次 embedding 预热。

```python
# 在 app 定义后添加 startup 事件
@app.on_event("startup")
async def startup_event():
    """预热 embedding 模型和 ChromaDB 连接"""
    try:
        from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
        ef = DefaultEmbeddingFunction()
        _ = ef(["预热"])
        LOGGER.info("embedding model warmed up")
    except Exception as exc:
        LOGGER.warning("embedding warmup failed (non-fatal): %s", exc)
```

**预期收益**：消除每次首次请求的 200-500ms embedding 加载延迟

---

### Task 1.4: 减少 structured_attempts 的重试等待时间

**原理**：当前 `KIMI_RETRY_WAIT_SECONDS=2`，每次结构化验证失败后等待 2 秒再重试。对于快速模型（3-8秒响应），2秒等待占额外开销的 25-66%。`structured_attempts` 已设为 1，但若未来调回 >1，此优化可减少等待。

**Files:**
- Modify: `D:\codex_project\Copywriting_optimizer\.env`

**实施**：
```
KIMI_RETRY_WAIT_SECONDS=0.5
```

**预期收益**：若发生重试，每次减少 1.5 秒等待

---

## Part 2: 评测体系建设

### 2.1 自动化指标层

**目标**：在每次优化请求完成后，自动计算一组客观指标，无需人工介入。

**文件结构**：
```
ad_copy_optimizer/
└── evaluation/
    ├── __init__.py
    ├── metrics.py          # 核心指标计算
    ├── comparator.py       # 原文 vs 优化文对比
    └── report.py           # 评测报告生成
```

#### Task 2.1.1: 创建基础评测模块

**Files:**
- Create: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\evaluation\__init__.py`
- Create: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\evaluation\metrics.py`

**核心指标体系**：

| 指标类别 | 指标名称 | 说明 | 计算方式 |
|---------|---------|------|---------|
| 卖点覆盖 | Selling Point Coverage | 优化文是否保留了原文核心卖点 | 关键词/短语命中率 |
| 卖点叠加 | Selling Point Gain | 优化文新增了多少爆款卖点 | 新增卖点计数 |
| 情感强度 | Emotion Intensity | 情感词密度对比 | 情感词典匹配统计 |
| 文案长度 | Copy Length Delta | 长度变化 | 字符数对比 |
| 结构完整性 | Structural Completeness | 是否有完整的产品描述结构 | 规则检查 |
| 文本多样性 | Text Diversity | 变体间差异度 | Jaccard/编辑距离 |
| 行动号召 | CTA Presence | 是否包含行动号召 | 规则匹配 |
| 可读性 | Readability Score | 文本易读程度 | 句长/词长统计 |

```python
# metrics.py
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CopyMetrics:
    selling_point_coverage: float = 0.0       # 0.0-1.0
    selling_point_gain: int = 0
    emotion_intensity: float = 0.0            # 情感词密度
    length: int = 0
    structural_completeness: float = 0.0       # 0.0-1.0
    cta_present: bool = False
    readability_score: float = 0.0            # 越低越易读
    variant_diversity: float = 0.0            # 变体间差异

    def to_dict(self) -> dict[str, Any]:
        return {
            "selling_point_coverage": self.selling_point_coverage,
            "selling_point_gain": self.selling_point_gain,
            "emotion_intensity": self.emotion_intensity,
            "length": self.length,
            "structural_completeness": self.structural_completeness,
            "cta_present": self.cta_present,
            "readability_score": self.readability_score,
            "variant_diversity": self.variant_diversity,
        }


@dataclass
class CompareResult:
    original_metrics: CopyMetrics
    optimized_metrics: CopyMetrics
    improvements: dict[str, float]
    overall_score: float  # 综合评分 0-100


def compute_metrics(text: str, selling_points: list[str], variants: list[str] | None = None) -> CopyMetrics:
    """计算单条文案的所有自动化指标"""
    ...

def compare_original_vs_optimized(
    original: str,
    optimized: str,
    original_selling_points: list[str],
    optimized_selling_points: list[str],
    variants: list[str] | None = None,
) -> CompareResult:
    """对比原文和优化文的指标差异"""
    ...

def batch_evaluate(requests: list[dict]) -> list[CompareResult]:
    """批量评估多条优化请求，输出聚合统计"""
    ...
```

#### Task 2.1.2: 将自动指标集成到 API 响应

**Files:**
- Modify: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\api\main.py`
- Modify: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\api\schemas.py`

在 `OptimizeResponse` 中添加 `Auto_Evaluation` 字段，每次优化完成后自动计算。

```python
# schemas.py 中添加
class AutoEvaluation(BaseModel):
    Original_Metrics: dict[str, Any] = Field(default_factory=dict)
    Optimized_Metrics: dict[str, Any] = Field(default_factory=dict)
    Improvements: dict[str, float] = Field(default_factory=dict)
    Overall_Score: float = 0.0

# OptimizeResponse 中添加
Auto_Evaluation: AutoEvaluation | None = None
```

---

### 2.2 人工盲测问卷层

**目标**：设计标准化的盲测问卷，让目标用户在不被告知来源的情况下评价文案质量。

**文件结构**：
```
ad_copy_optimizer/
└── evaluation/
    ├── survey_design.py    # 问卷生成逻辑
    └── survey_analysis.py  # 问卷结果分析
```

#### Task 2.2.1: 问卷生成模块

**Files:**
- Create: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\evaluation\survey_design.py`

**问卷设计原则**：
1. 每条评测样本包含 3 段文案：原文、AI优化文、竞品文案（随机排列，不标注来源）
2. 参评者对每组文案从多个维度打分（1-5 Likert 量表）
3. 含注意力检测题（如"本题请选3"）筛选无效问卷

```python
# survey_design.py

SURVEY_DIMENSIONS = [
    ("吸引力", "这则文案让你想点击/了解更多吗？"),
    ("清晰度", "文案表达是否清晰易懂？"),
    ("说服力", "文案是否让你相信这个产品值得购买？"),
    ("专业感", "文案看起来是否专业、可信？"),
    ("购买意愿", "看完这则文案，你有多大意愿购买？"),
    ("差异化", "这则文案让产品看起来与众不同吗？"),
]

@dataclass
class SurveyItem:
    item_id: str
    vertical: str
    original_text: str
    optimized_text: str
    competitor_text: str  # 从向量库召回的同垂类爆款原文
    display_order: list[str]  # ["original", "optimized", "competitor"] (随机)


def generate_survey_batch(
    vertical_ids: list[str],
    samples_per_vertical: int = 10,
    output_format: str = "csv",
) -> list[SurveyItem]:
    """生成一批问卷题目"""
    ...

def export_survey_csv(items: list[SurveyItem], output_path: str):
    """导出为可导入问卷平台的CSV"""
    ...

def get_questionnaire_distribution_channels() -> dict:
    """返回推荐的分发渠道和策略"""
    return {
        "channels": [
            "电商粉丝群/用户社群（最精准）",
            "问卷星/腾讯问卷互填社区",
            "小红书/抖音家居类话题小额投放",
            "内部员工+朋友圈裂变",
        ],
        "incentive": "建议设置红包/优惠券激励，提高完答率",
        "duration": "每份问卷约5-8分钟",
    }
```

#### Task 2.2.2: 问卷结果分析模块

**Files:**
- Create: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\evaluation\survey_analysis.py`

```python
# survey_analysis.py
from dataclasses import dataclass
import numpy as np

@dataclass
class SurveyResult:
    total_responses: int
    valid_responses: int  # 通过注意力检测的
    dimension_scores: dict[str, dict[str, float]]  # {维度: {"original": 均值, "optimized": 均值, "competitor": 均值}}
    p_values: dict[str, float]  # 配对t检验 p值
    effect_sizes: dict[str, float]  # Cohen's d
    overall_winner: str  # "optimized" / "original" / "competitor" / "tie"
    winning_margin: float  # 优化文领先幅度


def analyze_survey_csv(csv_path: str) -> SurveyResult:
    """从问卷平台导出的CSV分析结果"""
    ...

def generate_survey_report(result: SurveyResult) -> str:
    """生成可读的评测报告 Markdown"""
    ...
```

---

### 2.3 效率对比层

**目标**：量化AI辅助文案生产的效率提升。

#### Task 2.3.1: 效率对比指标

**Files:**
- Create: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\evaluation\efficiency.py`

```python
# efficiency.py

@dataclass
class EfficiencyMetrics:
    ai_time_seconds: float       # AI优化耗时
    estimated_human_time_minutes: float  # 估算纯人工撰写时间
    speedup_ratio: float         # 效率提升倍数
    variants_count: int          # 产生变体数
    revisions_saved: int         # 省去的修改轮次

# 行业基准（可调整）：
# 一条电商文案纯人工撰写：10-30分钟
# AI优化：约2分钟 + 人工微调5分钟 = 7分钟
# 效率提升：30/7 = 4.3倍
```

---

### 2.4 评测执行脚本

**Files:**
- Create: `D:\codex_project\Copywriting_optimizer\scripts\run_evaluation.py`

一站式脚本来：
1. 对指定垂类生成 N 条优化结果
2. 自动计算所有自动指标
3. 生成问卷 CSV 文件
4. 输出评测摘要报告

---

## Part 3: 评测前端面板

### Task 3.1: 在 Streamlit 前端添加评测面板

**Files:**
- Modify: `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\app.py`

在 Streamlit 侧边栏添加 "评测面板" 页面，展示：
- 自动化指标实时图表
- 历史评测记录
- 问卷生成入口

---

## Assumptions & Decisions

1. **模型不变**：继续使用 Kimi K2.6，不切换模型
2. **并行安全**：OpenAI SDK client 是线程安全的，`extract_features` 和 `extract_image_copy` 使用不同 prompt 无状态冲突
3. **评测指标权重**：后续可根据实际数据调整各指标权重
4. **问卷平台**：推荐使用问卷星或腾讯问卷，生成兼容CSV格式
5. **统计方法**：采用配对t检验 + Cohen's d 效应量，满足学术/商业论证标准

## Verification

1. **速度优化验证**：发送 3 条不同文案的 API 请求，记录耗时，对比优化前后
2. **自动指标验证**：检查 API 响应中 `Auto_Evaluation` 字段完整且数值合理
3. **问卷生成验证**：运行 `run_evaluation.py`，检查生成的 CSV 可在问卷平台导入
4. **前端验证**：打开 Streamlit 确认评测面板正常渲染
