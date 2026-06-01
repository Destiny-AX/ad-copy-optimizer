"""将 repair 阈值从 0.5 提高到 0.8，进一步减少不必要的追加"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\selling_points.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(
    'if preservation.Preservation_Coverage >= 0.5:',
    'if preservation.Preservation_Coverage >= 0.8:'
)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Repair threshold raised to 0.8')
