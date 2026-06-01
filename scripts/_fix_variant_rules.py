"""修复 llm_client.py 中 _format_multi_variant_rules 与 PROMPT_C 的矛盾"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\llm_client.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

old = '''    @staticmethod
    def _format_multi_variant_rules() -> str:
        return (
            "三个差异化版本：\\n"
            "conversion: 痛点→解决方案，行动导向\\n"
            "content: 场景化软植入，情感共鸣\\n"
            "short: 口语化短文案，适合信息流"
        )'''

new = '''    @staticmethod
    def _format_multi_variant_rules() -> str:
        return (
            "三个差异化版本：\\n"
            "preserve: 保守保真版，尽量保留原文气质与核心卖点，只做最必要的微调\\n"
            "conversion: 转化增强版，在不编造成分的前提下增强购买动机和行动引导\\n"
            "style: 风格提炼版，提升语言质感与品牌表达，更具审美吸引力"
        )'''

if old in content:
    content = content.replace(old, new)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('Bug2 fix applied: _format_multi_variant_rules aligned with PROMPT_C')
else:
    print('ERROR: old text not found in llm_client.py')
