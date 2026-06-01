"""进一步修复 repair_rewrite_for_preservation：只在覆盖率低于0.5时才修复，避免追加重复片段"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\selling_points.py'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 找到 repair_rewrite_for_preservation 函数
start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if 'def repair_rewrite_for_preservation(' in line:
        start_idx = i
    if start_idx is not None and i > start_idx and line.strip().startswith('def '):
        end_idx = i
        break

if start_idx is None:
    print('ERROR: repair_rewrite_for_preservation not found')
    exit(1)

new_func = '''def repair_rewrite_for_preservation(
    preservation: SellingPointPreservation,
    rewritten_text: str,
) -> str:
    rewritten = (rewritten_text or "").strip()
    if preservation.Preservation_Coverage >= 0.5:
        return rewritten
    missing = list(preservation.Missing_SellingPoints_After_Rewrite)
    if not missing:
        return rewritten
    missing_phrases = [point for point in missing[:2] if point and point not in rewritten]
    if not missing_phrases:
        return rewritten
    supplement = "，".join(missing_phrases)
    if not rewritten:
        return supplement
    if rewritten.endswith(("。", "！", "？", "!")):
        return f"{rewritten}{supplement}"
    return f"{rewritten}，{supplement}"

'''

if end_idx is not None:
    new_lines = lines[:start_idx] + [new_func] + lines[end_idx:]
else:
    new_lines = lines[:start_idx] + [new_func]

with open(path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('repair_rewrite_for_preservation further fix applied')
