"""彻底禁用 repair_rewrite_for_preservation — 直接返回原文"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\selling_points.py'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if 'def repair_rewrite_for_preservation(' in line:
        start_idx = i
    if start_idx is not None and i > start_idx and line.strip().startswith('def '):
        end_idx = i
        break

if start_idx is None:
    print('ERROR: function not found')
    exit(1)

new_func = '''def repair_rewrite_for_preservation(
    preservation: SellingPointPreservation,
    rewritten_text: str,
) -> str:
    return (rewritten_text or "").strip()

'''

if end_idx is not None:
    new_lines = lines[:start_idx] + [new_func] + lines[end_idx:]
else:
    new_lines = lines[:start_idx] + [new_func]

with open(path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print('repair_rewrite_for_preservation disabled')
