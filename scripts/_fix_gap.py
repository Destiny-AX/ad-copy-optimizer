"""修复 rewrite_strategy.py 中的 max_gap_injection 值"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\rewrite_strategy.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('max_gap_injection=0,', 'max_gap_injection=1,', 1)
content = content.replace('max_gap_injection=1,', 'max_gap_injection=2,', 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('max_gap_injection fix applied')
