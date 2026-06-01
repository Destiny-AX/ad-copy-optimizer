"""修复 app.py 评测模块 - 用逐行操作避免转义问题"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\app.py'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# ===== 修复1: 找到并替换硬编码指标块 =====
# old: lines with 卖点覆盖率 86% etc
# 从 "# ========== 评测面板 ==========" 开始
eval_section_start = None
hardcoded_end = None
for i, line in enumerate(lines):
    if '# ========== 评测面板 ==========' in line:
        eval_section_start = i
    if eval_section_start is not None and i > eval_section_start:
        if 'st.subheader("📋 盲测问卷生成")' in line:
            hardcoded_end = i
            break

if eval_section_start is not None and hardcoded_end is not None:
    new_block = '''# ========== 评测面板 ==========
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
        caps = eval_result.covered_selling_points[:5]
        st.caption("已覆盖卖点: " + " | ".join(caps))
    if eval_result.emotion_words_found:
        words = eval_result.emotion_words_found[:8]
        st.caption("情绪词命中: " + " | ".join(words))
    if eval_result.cta_presence:
        st.caption(f'行动号召: ✅ 包含[{eval_result.cta_phrase}]')
else:
    st.info(
        "请先在左侧提交文案优化，完成后将在此展示自动评测结果。",
        icon=":material/analytics:",
    )

'''
    new_lines = lines[:eval_section_start] + [new_block] + lines[hardcoded_end:]
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print("✅ 修复1: 硬编码指标 → 实时自动评测")
else:
    print(f"❌ 修复1: 找不到目标块 start={eval_section_start} end={hardcoded_end}")
