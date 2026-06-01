"""修复 app.py 评测模块三处问题"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\app.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# ===== 修复1: 硬编码指标 → 实时自动评测 =====
old1 = """# ========== 评测面板 ==========
st.divider()
st.header("📊 文案优化效果评测")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("卖点覆盖率", "86%", "+12%")
with col2:
    st.metric("情绪强度", "0.72", "+0.15")
with col3:
    st.metric("综合评分", "78.5", "+11.3")"""

new1 = """# ========== 评测面板 ==========
st.divider()
st.header("📊 文案优化效果评测")

payload = st.session_state.get("result_payload")
if payload and not payload.get("Error"):
    from ad_copy_optimizer.evaluation.metrics import compute_auto_evaluation
    from ad_copy_optimizer.core.models import CopyVariant, ExtractedFeatures, SellingPointPreservation

    optimized_text = payload.get("Optimized_Copy", "")
    variants_raw = payload.get("Copy_Variants") or []
    variants = [CopyVariant(**v) for v in variants_raw]
    sp_raw = payload.get("Selling_Point_Preservation") or {}
    sp = SellingPointPreservation(**sp_raw) if sp_raw else None
    user_features_raw = payload.get("User_Features") or {}
    user_features = ExtractedFeatures(**user_features_raw) if user_features_raw else None

    eval_result = compute_auto_evaluation(
        optimized_text=optimized_text,
        variants=variants,
        user_features=user_features,
        selling_point_preservation=sp,
    )

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("卖点覆盖率", f"{eval_result.selling_point_coverage * 100:.0f}%")
    with col2:
        st.metric("情绪强度", f"{eval_result.emotion_intensity:.2f}")
    with col3:
        st.metric("可读性", f"{eval_result.readability_score:.0f}")
    with col4:
        st.metric("变体差异化度", f"{eval_result.variant_diversity * 100:.0f}%")
    with col5:
        st.metric("综合评分", f"{eval_result.overall_score:.0f}")

    if eval_result.covered_selling_points:
        st.caption(f"已覆盖卖点: {' · '.join(eval_result.covered_selling_points[:5])}")
    if eval_result.emotion_words_found:
        st.caption(f"情绪词命中: {' · '.join(eval_result.emotion_words_found[:8])}")
    if eval_result.cta_presence:
        st.caption(f"行动号召: ✅ 包含「{eval_result.cta_phrase}」")
else:
    st.info(
        "请先在左侧提交文案优化，完成优化后将在此展示自动评测结果（卖点覆盖率、情绪强度、可读性、变体差异化度、综合评分）。",
        icon=":material/analytics:",
    )"""

if old1 in content:
    content = content.replace(old1, new1)
    print("✅ 修复1: 硬编码指标 → 实时自动评测")
else:
    print("❌ 修复1: 模式不匹配，跳过")

# ===== 修复2: 效率对比表改为动态数据 =====
old2 = """st.subheader("📈 效率对比")
st.markdown("""
| 基准 | 耗时 | 本系统 | 提升 |
|------|------|--------|------|
| 人工专家撰写 | ~300s | ~70s | **4.3x** |
| 人工初级撰写 | ~600s | ~70s | **8.6x** |
| LLM 单次调用 | ~25s | ~70s | 质量更高 |
| 本系统 v1 | ~134s | ~70s | **1.9x** |
""")"""

new2 = """st.subheader("📈 效率对比")
payload_for_efficiency = st.session_state.get("result_payload")
if payload_for_efficiency and not payload_for_efficiency.get("Error"):
    from ad_copy_optimizer.evaluation.efficiency import build_efficiency_report

    total_s = float(payload_for_efficiency.get("Total_Seconds") or 0.0)
    node_timings = payload_for_efficiency.get("Node_Timings") or {}
    llm_calls = (
        int(node_timings.get("feature_parse_llm_calls", 1))
        + int(node_timings.get("rewrite_llm_calls", 1))
        + 1
    )
    est_tokens = 2800

    if total_s > 0:
        report = build_efficiency_report(total_s, llm_calls, est_tokens)
        rows = []
        for comp in report.get("comparisons", []):
            bm = comp.get("benchmark", "")
            bm_s = comp.get("benchmark_seconds", 0)
            our_s = comp.get("our_seconds", 0)
            faster = comp.get("our_faster", False)
            delta = abs(comp.get("delta_seconds", 0))
            if faster:
                ratio = f"{(bm_s / max(our_s, 0.1)):.1f}x"
                gain_text = f"快 {delta:.0f}s，**{ratio}**"
            else:
                gain_text = f"慢 {delta:.0f}s"
            rows.append(f"| {bm} | ~{bm_s:.0f}s | ~{our_s:.0f}s | {gain_text} |")
        table = "| 基准 | 基准耗时 | 本次耗时 | 对比 |\n"
        table += "|------|----------|----------|------|\n"
        table += "\n".join(rows)
        st.markdown(table)
    else:
        st.caption("暂无本次耗时数据")
else:
    st.markdown("""
| 基准 | 耗时 | 说明 |
|------|------|------|
| 人工专家撰写 | ~300s | 资深文案撰写1条 |
| 人工初级撰写 | ~600s | 初级文案撰写1条 |
| LLM 单次调用 | ~25s | 直调大模型，无质量约束 |
| 本系统 | 视输入复杂度而定 | 特征解析+召回+差分+重写 |
""")"""

if old2 in content:
    content = content.replace(old2, new2)
    print("✅ 修复2: 效率对比 → 动态数据")
else:
    print("❌ 修复2: 模式不匹配，跳过")

# ===== 修复3: 问卷生成接入真实API结果 =====
old3 = """if st.button("🔄 生成评测样本并导出问卷", type="primary"):
    import tempfile
    from pathlib import Path
    from ad_copy_optimizer.evaluation.survey_design import SurveyDesigner, SurveyItem

    with tempfile.TemporaryDirectory() as tmpdir:
        designer = SurveyDesigner(Path(tmpdir))
        items = []
        for i in range(num_samples):
            items.append(SurveyItem(
                sample_id=f"sample_{i+1:03d}",
                vertical_id="candle_001",
                vertical_name="香薰蜡烛",
                original_text="示例原文案（需从API获取）",
                optimized_text="示例优化文案（需从API获取）",
                variant_key="conversion",
                variant_name="转化增强版",
            ))"""

new3 = """if st.button("🔄 生成评测样本并导出问卷", type="primary"):
    import tempfile
    from pathlib import Path
    from ad_copy_optimizer.evaluation.survey_design import SurveyDesigner, SurveyItem

    survey_payload = st.session_state.get("result_payload")
    has_survey_data = survey_payload and not survey_payload.get("Error")

    with tempfile.TemporaryDirectory() as tmpdir:
        designer = SurveyDesigner(Path(tmpdir))
        items = []
        for i in range(num_samples):
            if has_survey_data and i == 0:
                user_text_val = st.session_state.get("_last_user_text", "示例原文案")
                optimized_val = survey_payload.get("Optimized_Copy", "示例优化文案")
                vid_val = st.session_state.get("selected_vertical_id", "unknown")
                vn_val = STATIC_VERTICAL_INDEX.get(vid_val, selected_spec).display_name
            else:
                user_text_val = f"示例原文案{i+1}（可在左侧提交更多文案来扩充）"
                optimized_val = f"示例优化文案{i+1}（可在左侧提交更多文案来扩充）"
                vid_val = "sample"
                vn_val = "示例垂类"

            items.append(SurveyItem(
                sample_id=f"sample_{i+1:03d}",
                vertical_id=vid_val,
                vertical_name=vn_val,
                original_text=user_text_val,
                optimized_text=optimized_val,
                variant_key="conversion",
                variant_name="转化增强版",
            ))"""

if old3 in content:
    content = content.replace(old3, new3)
    print("✅ 修复3: 问卷生成 → 接入真实API结果")
else:
    print("❌ 修复3: 模式不匹配，跳过")

# 保存用户输入的原文案以便问卷使用
old_submit = """        if submit:
            st.session_state["result_payload"] = None
            st.session_state["api_error_message"] = None"""

new_submit = """        if submit:
            st.session_state["result_payload"] = None
            st.session_state["api_error_message"] = None
            st.session_state["_last_user_text"] = user_text"""

if old_submit in content:
    content = content.replace(old_submit, new_submit)
    print("✅ 附加修复: 保存用户输入原文案到 session")
else:
    print("❌ 附加修复: submit模式不匹配")

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("\n=== 评测模块修复完成 ===")
