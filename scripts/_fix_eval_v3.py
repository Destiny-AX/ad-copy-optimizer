"""修复 app.py 效率对比表 和 问卷生成"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\app.py'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# ===== 修复2: 效率对比表 → 动态数据 =====
eff_start = None
eff_end = None
for i, line in enumerate(lines):
    if 'st.subheader("📈 效率对比")' in line:
        eff_start = i
    if eff_start is not None and i > eff_start and 'st.subheader("🔍 问卷结果分析")' in line:
        eff_end = i
        break

if eff_start is not None and eff_end is not None:
    new_eff = '''st.subheader("📈 效率对比")
payload_for_eff = st.session_state.get("result_payload")
if payload_for_eff and not payload_for_eff.get("Error"):
    from ad_copy_optimizer.evaluation.efficiency import build_efficiency_report
    total_s = float(payload_for_eff.get("Total_Seconds") or 0.0)
    node_timings = payload_for_eff.get("Node_Timings") or {}
    llm_calls = int(node_timings.get("feature_parse_llm_calls", 1)) + int(node_timings.get("rewrite_llm_calls", 1)) + 1
    if total_s > 0:
        report = build_efficiency_report(total_s, llm_calls, 2800)
        rows = []
        for comp in report.get("comparisons", []):
            bm = comp["benchmark"]
            bm_s = comp["benchmark_seconds"]
            our_s = comp["our_seconds"]
            faster = comp["our_faster"]
            delta = abs(comp["delta_seconds"])
            if faster:
                gain = f"快 {delta:.0f}s，快 {(bm_s/max(our_s,0.1)):.1f}x"
            else:
                gain = f"慢 {delta:.0f}s"
            rows.append(f"| {bm} | ~{bm_s:.0f}s | ~{our_s:.0f}s | {gain} |")
        header = "| 基准 | 基准耗时 | 本次耗时 | 对比 |"
        sep = "|------|----------|----------|------|"
        table = header + "\\n" + sep + "\\n" + "\\n".join(rows)
        st.markdown(table)
    else:
        st.caption("暂无本次耗时数据")
else:
    st.markdown(
        "| 基准 | 耗时 | 说明 |\\\\n"
        "|------|------|------|\\\\n"
        "| 人工专家撰写 | ~300s | 资深文案撰写1条 |\\\\n"
        "| 人工初级撰写 | ~600s | 初级文案撰写1条 |\\\\n"
        "| LLM 单次调用 | ~25s | 直调大模型，无质量约束 |\\\\n"
        "| 本系统 | ~70-200s | 特征解析+召回+差分+重写 |"
    )

'''
    new_lines = lines[:eff_start] + [new_eff] + lines[eff_end:]
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print("✅ 修复2: 效率对比表 → 动态数据")
else:
    print(f"❌ 修复2: 找不到目标块 start={eff_start} end={eff_end}")

# ===== 重新读取以便修复3 =====
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# ===== 修复3: 问卷生成 → 接入真实API结果 =====
survey_start = None
for i, line in enumerate(lines):
    if '示例原文案（需从API获取）' in line:
        survey_start = i
        break

if survey_start is not None:
    # 替换那行
    old_line = lines[survey_start]
    if 'original_text=' in old_line:
        # 替换整个 SurveyItem 构造块，从 for 循环到 ]
        form_start = None
        for j in range(survey_start, -1, -1):
            if 'for i in range(num_samples):' in lines[j]:
                form_start = j
                break
        if form_start is None:
            # 找最近的上一行不缩进的
            for j in range(survey_start, -1, -1):
                stripped = lines[j].strip()
                if stripped.startswith('items = []') or stripped.startswith('items.append'):
                    form_start = j
                    break

        if form_start is not None:
            # 替换从 form_start 到包含 '示例优化文案' 的那个 items.append 块的结尾
            block_end = None
            for j in range(survey_start, len(lines)):
                if ')]' in lines[j] and j > form_start + 4 and '示例' not in lines[j]:
                    block_end = j + 1
                    break

            if block_end is not None:
                new_survey = '''            if st.session_state.get("result_payload") and not st.session_state["result_payload"].get("Error"):
                sp_for_survey = st.session_state["result_payload"]
                user_txt = st.session_state.get("_last_user_text", "示例原文案")
                opt_txt = sp_for_survey.get("Optimized_Copy", "示例优化文案")
                vid_s = st.session_state.get("selected_vertical_id", "unknown")
                vn_s = STATIC_VERTICAL_INDEX.get(vid_s, selected_spec).display_name
            else:
                user_txt = "示例原文案（请先在左侧提交文案优化）"
                opt_txt = "示例优化文案（请先在左侧提交文案优化）"
                vid_s = "sample"
                vn_s = "示例垂类"

            items.append(SurveyItem(
                sample_id=f"sample_{i+1:03d}",
                vertical_id=vid_s,
                vertical_name=vn_s,
                original_text=user_txt,
                optimized_text=opt_txt,
                variant_key="conversion",
                variant_name="转化增强版",
            ))
'''
                new_lines = lines[:form_start] + [new_survey] + lines[block_end:]
                with open(path, 'w', encoding='utf-8') as f:
                    f.writelines(new_lines)
                print("✅ 修复3: 问卷生成 → 接入真实API结果")
            else:
                print("❌ 修复3: 找不到SurveyItem块结尾")
        else:
            print("❌ 修复3: 找不到items.append开始")
    else:
        print("❌ 修复3: 不是预期的original_text行")
else:
    print("❌ 修复3: 找不到示例原文案")

# ===== 附加修复: 保存用户输入原文案 =====
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

submit_found = False
for i, line in enumerate(lines):
    if 'st.session_state["result_payload"] = None' in line:
        # 查看下一行是否是 api_error_message
        if i+1 < len(lines) and 'st.session_state["api_error_message"] = None' in lines[i+1]:
            old_pair = lines[i] + lines[i+1]
            new_pair = '            st.session_state["result_payload"] = None\n            st.session_state["api_error_message"] = None\n            st.session_state["_last_user_text"] = user_text\n'
            lines[i] = '            st.session_state["result_payload"] = None\n'
            lines[i+1] = '            st.session_state["api_error_message"] = None\n'
            lines.insert(i+2, '            st.session_state["_last_user_text"] = user_text\n')
            submit_found = True
            break

if submit_found:
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print("✅ 附加修复: 保存用户输入原文案到 session")
else:
    print("⚠️ 附加修复: 未找到submit块（可能已存在）")

print("\n=== 评测模块修复完成 ===")
