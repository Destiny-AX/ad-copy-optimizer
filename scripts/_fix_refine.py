"""修复 refine_rewrite_variants 中的破坏性拼接逻辑"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\rewrite_strategy.py'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 找到 refine_rewrite_variants 函数的起始行
start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if 'def refine_rewrite_variants(' in line:
        start_idx = i
    if start_idx is not None and i > start_idx and line.strip().startswith('def '):
        end_idx = i
        break

if start_idx is None:
    print('ERROR: refine_rewrite_variants not found')
    exit(1)

# 替换整个函数
new_func = '''def refine_rewrite_variants(
    rewrite: StrategyRewrite,
    *,
    user_text: str,
    preservation: SellingPointPreservation,
    profile: RewriteStyleProfile,
) -> StrategyRewrite:
    base_text = (user_text or "").strip()
    evidence_lines = preservation.User_Must_Keep_Quotes or preservation.Evidence_Copy_Phrases
    variants_by_key = {variant.Version_Key: variant for variant in rewrite.Copy_Variants}

    preserve_variant = variants_by_key.get("preserve")
    if preserve_variant:
        preserve_text = preserve_variant.Optimized_Copy.strip()
        if not preserve_text and base_text:
            preserve_text = base_text
        variants_by_key["preserve"] = preserve_variant.model_copy(update={"Optimized_Copy": preserve_text})

    conversion_variant = variants_by_key.get("conversion")
    if conversion_variant:
        conversion_text = conversion_variant.Optimized_Copy.strip()
        if not conversion_text and base_text:
            conversion_text = base_text
        variants_by_key["conversion"] = conversion_variant.model_copy(update={"Optimized_Copy": conversion_text})

    style_variant = variants_by_key.get("style")
    if style_variant:
        style_text = style_variant.Optimized_Copy.strip()
        if not style_text and base_text:
            style_text = base_text
        variants_by_key["style"] = style_variant.model_copy(update={"Optimized_Copy": style_text})

    variants_by_key = _ensure_variant_distinctness(
        variants_by_key,
        base_text=base_text,
        evidence_lines=evidence_lines,
        preservation=preservation,
    )

    ordered_variants = [variants_by_key[key] for key in ("preserve", "conversion", "style") if key in variants_by_key]
    primary_key = "conversion"
    primary_copy = next(
        (variant.Optimized_Copy for variant in ordered_variants if variant.Version_Key == primary_key and variant.Optimized_Copy),
        rewrite.Optimized_Copy,
    )
    if not primary_copy:
        primary_copy = next((variant.Optimized_Copy for variant in ordered_variants if variant.Optimized_Copy), "")

    return rewrite.model_copy(update={"Optimized_Copy": primary_copy, "Copy_Variants": ordered_variants})

'''

if end_idx is not None:
    new_lines = lines[:start_idx] + [new_func] + lines[end_idx:]
else:
    new_lines = lines[:start_idx] + [new_func]

with open(path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('refine_rewrite_variants fix applied')
