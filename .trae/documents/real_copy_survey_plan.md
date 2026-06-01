# 真实文案盲测问卷生成计划

## 背景

之前的问卷存在两个严重问题：
1. **编造了不存在的垂类**（食品、护肤）——系统只有4个京东垂类
2. **原文案是商品标题而非营销文案**——商品标题是SEO关键词堆砌，不是商家营销文案

本次任务：从京东商品详情页抓取真实商家营销文案作为基线，交给优化程序生成优化版，再组成盲测问卷。

## 5个执行步骤

### Task 1: 清理历史无效问卷文件

**目标文件**（全部删除）：
- `scripts/output/survey_data/盲测问卷_真实垂类.csv` — 含不存在的垂类（护肤、食品）
- `scripts/output/survey_data/盲测问卷_问卷星格式.csv` — 同上
- `scripts/output/survey_data/问卷星导入模板.csv` — 同上
- `scripts/output/survey_data/问卷星导入模板_完整版.csv` — 同上
- `scripts/output/surveys/` 目录下的旧文件：
  - `blind_survey.csv` — 纯虚构数据
  - `blind_survey.guide.md` — 配套说明
  - `blind_survey_filled.csv` — 虚构填写数据
  - `blind_survey_filled.report.json` — 虚构分析结果

**方法**：用 Python 脚本逐个删除，处理文件占用情况（重试+跳过）。

### Task 2: 从京东详情页抓取真实商家营销文案

**创建脚本**: `scripts/fetch_real_copy.py`

**核心逻辑**：
1. 从4个垂类的 `raw_data.csv` 中各读取前5个商品（按销量排序），获取 `product_url`
2. 复用 `JDRankingCrawler._ensure_browser_page()` + `_extract_marketing_lines_from_body()` 的逻辑
3. 用 Playwright CDP 连接已登录的 Chrome（端口9223），逐个打开商品详情页
4. 提取 body 文本中的营销短句（4-120字，关键词过滤）
5. 对每个商品，将提取到的营销文案行拼接为一段完整文案
6. 保存为 `scripts/output/survey_data/real_copy_raw.csv`，格式：
   ```
   sample_id, vertical_id, vertical_name, product_id, product_title, product_url, original_copy
   ```

**关键约束**：
- Chrome 必须已登录京东（用户已确认）
- CDP 端口 9223
- 每个页面等待 3-5 秒加载
- 如果某商品提取不到营销文案（<3行），跳过并取下一个商品
- 每个垂类最终确保5个有效样本

**4个垂类**：
| vertical_id | 垂类名 |
|---|---|
| jd_home_fragrance | 家居香氛 |
| jd_drip_coffee | 挂耳咖啡 |
| jd_perfume | 香水香氛 |
| jd_coffee_beans | 咖啡豆 |

### Task 3: 调用 API 优化抓取到的文案

**创建脚本**: `scripts/optimize_real_copy.py`

**核心逻辑**：
1. 读取 `real_copy_raw.csv`
2. 逐条调用 `POST http://localhost:8000/api/v1/optimize`
   - 请求体：`{"Vertical_Id": "jd_home_fragrance", "User_Text": "原始文案..."}`
3. 从响应中提取：
   - `Optimized_Copy`：主优化文案
   - `Copy_Variants`：多版本文案（取第一个 variant 作为备选）
4. 保存为 `scripts/output/survey_data/real_copy_optimized.csv`，格式：
   ```
   sample_id, vertical_id, vertical_name, product_id, product_title, product_url, original_copy, optimized_copy
   ```

**前置条件**：
- FastAPI 后端必须已启动（端口8000）
- 如果后端未运行，脚本先尝试启动

**优化策略**：
- 串行调用（避免并发导致 LLM 限流）
- 每次调用间隔 2 秒
- 总计20个样本，预计耗时 20-30 分钟

### Task 4: 生成盲测问卷 CSV

**创建脚本**: `scripts/generate_blind_survey.py`

**核心逻辑**：
1. 读取 `real_copy_optimized.csv`
2. 复用 `SurveyDesigner.generate_blind_survey_csv()` 的逻辑
3. 每个样本：原文案 vs 优化文案，A/B 顺序随机
4. 生成两个文件：
   - `scripts/output/survey_data/盲测问卷_真实文案.csv` — 完整版（含注释列，用于内部追踪）
   - `scripts/output/survey_data/问卷星导入_真实文案.csv` — 问卷星格式（精简列，可直接导入）

**问卷星格式说明**：
- 问卷星导入需要特定格式，每行一道题
- 列：题号、垂类标签、文案A、文案B、Q1_A购买意愿、Q1_B购买意愿、Q2_A信任感、Q2_B信任感、Q3_A传播意愿、Q3_B传播意愿、Q4整体偏好、Q5偏好原因
- 编码：UTF-8 with BOM（问卷星要求）

### Task 5: 生成问卷使用说明

**创建**: `scripts/output/survey_data/问卷使用说明.md`

**内容**：
- 问卷设计说明（盲测A/B、5点Likert量表）
- 问卷星导入步骤
- 分发渠道建议
- 数据回收后的分析流程（上传到 Streamlit 面板）

## 文件产出汇总

| 文件 | 说明 |
|---|---|
| `scripts/fetch_real_copy.py` | 抓取脚本 |
| `scripts/optimize_real_copy.py` | 优化脚本 |
| `scripts/generate_blind_survey.py` | 问卷生成脚本 |
| `scripts/output/survey_data/real_copy_raw.csv` | 抓取的原始文案 |
| `scripts/output/survey_data/real_copy_optimized.csv` | 优化后的文案 |
| `scripts/output/survey_data/盲测问卷_真实文案.csv` | 完整盲测问卷 |
| `scripts/output/survey_data/问卷星导入_真实文案.csv` | 问卷星格式 |
| `scripts/output/survey_data/问卷使用说明.md` | 使用说明 |

## 风险与应对

1. **Chrome CDP 连接失败** → 提示用户启动 Chrome 并开启 CDP 端口
2. **详情页提取不到营销文案** → 扩大关键词列表，或降低过滤阈值
3. **API 优化超时/失败** → 重试机制（最多3次），失败样本标记后跳过
4. **文件占用无法删除** → 重试3次，仍失败则跳过并记录
