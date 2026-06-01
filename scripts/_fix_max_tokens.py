"""修复 llm_client.py 中 rewrite 阶段的 max_tokens 从 600 增加到 1200"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\llm_client.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# rewrite_copy 方法中的 max_tokens=600 -> max_tokens=1200
old = '''        return self.invoke_structured(
            prompt=prompt,
            response_model=StrategyRewrite,
            max_tokens=600,
            stage_key="rewrite",
        )'''

new = '''        return self.invoke_structured(
            prompt=prompt,
            response_model=StrategyRewrite,
            max_tokens=1200,
            stage_key="rewrite",
        )'''

if old in content:
    content = content.replace(old, new)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('Bug5 fix applied: rewrite max_tokens 600 -> 1200')
else:
    print('ERROR: rewrite max_tokens pattern not found')
