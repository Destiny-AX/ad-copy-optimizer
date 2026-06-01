"""修复3: 问卷生成的SurveyItem块 接入真实API结果"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\app.py'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 找到 for i in range(num_samples): 开头的 SurveyItem 构造块
for_start = None
for i, line in enumerate(lines):
    if 'for i in range(num_samples):' in line and 'original_text' in lines[i+1]:
        for_start = i
        break

if for_start is None:
    # 回退：找到包含 original_text="示例原文案" 的 items.append 块
    for i, line in enumerate(lines):
        if 'original_text="示例原文案' in line:
            # 从上一行 items.append 开始
            for j in range(i, -1, -1):
                if 'for i in range(num_samples):' in lines[j]:
                    for_start = j
                    break
            break

if for_start is None:
    print("❌ 找不到SurveyItem块开头")
    exit(1)

# 找块结尾：for循环体结束后的下一个顶格或相同缩进的非空行
block_end = None
for j in range(for_start + 1, len(lines)):
    stripped = lines[j].strip()
    if stripped == '':
        continue
    indent = len(lines[j]) - len(lines[j].lstrip())
    for_indent = len(lines[for_start]) - len(lines[for_start].lstrip())
    if indent == for_indent and stripped and not stripped.startswith('items.append') and not stripped.startswith('original_text') and not stripped.startswith('optimized_text') and not stripped.startswith('sample_id') and not stripped.startswith('vertical_id') and not stripped.startswith('vertical_name') and not stripped.startswith('variant_key') and not stripped.startswith('variant_name') and not stripped.startswith(')]'):
        block_end = j
        break
    # 如果是 )) 并且后面有空行然后缩进回去了
    if stripped == '))':
        for k in range(j+1, min(j+3, len(lines))):
            if lines[k].strip() and not lines[k].strip().startswith('#'):
                if (len(lines[k]) - len(lines[k].lstrip())) == for_indent:
                    block_end = k
                    break
        if block_end is None:
            block_end = j + 1
        break

if block_end is None:
    block_end = for_start + 10  # 兜底

print(f"替换范围: 行 {for_start+1} 到 {block_end}（共 {block_end - for_start} 行）")

new_block = """        for i in range(num_samples):
            if i == 0 and st.session_state.get("result_payload") and not st.session_state["result_payload"].get("Error"):
                sp_val = st.session_state["result_payload"]
                user_txt = st.session_state.get("_last_user_text", "示例原文案")
                opt_txt = sp_val.get("Optimized_Copy", "示例优化文案")
                vid_s = st.session_state.get("selected_vertical_id", "unknown")
                vn_s = STATIC_VERTICAL_INDEX.get(vid_s, selected_spec).display_name
            else:
                user_txt = f"示例原文案（需先在左侧提交文案优化）"
                opt_txt = f"示例优化文案（需先在左侧提交文案优化）"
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
"""

new_lines = lines[:for_start] + [new_block] + lines[block_end:]
with open(path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ 修复3: 问卷生成 → 接入真实API结果")
