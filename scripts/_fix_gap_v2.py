"""修正 max_gap_injection 值：poster=1, hybrid=2, detail=2"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\rewrite_strategy.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 当前错误状态：poster=2, hybrid=1, detail=2
# 目标状态：poster=1, hybrid=2, detail=2

# 用上下文精确替换
content = content.replace(
    'style_mode="poster",\n            preserve_style_first=True,\n            max_gap_injection=2,',
    'style_mode="poster",\n            preserve_style_first=True,\n            max_gap_injection=1,'
)

content = content.replace(
    'style_mode="hybrid",\n            preserve_style_first=True,\n            max_gap_injection=1,',
    'style_mode="hybrid",\n            preserve_style_first=True,\n            max_gap_injection=2,'
)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

# 验证
with open(path, 'r', encoding='utf-8') as f:
    for line in f:
        if 'max_gap_injection' in line:
            print(line.rstrip())
