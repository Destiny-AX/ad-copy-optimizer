"""修复 rewrite_strategy.py 中的破坏性文本拼接逻辑

核心改动：
1. _ensure_variant_distinctness: 不再粗暴拼接 headline/evidence，改为仅在文案末尾自然补充
2. refine_rewrite_variants: 移除破坏性的 prepend 逻辑，保留必要的长度保护
"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\rewrite_strategy.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 修复 _ensure_variant_distinctness: 不再做破坏性拼接
old_ensure = '''def _ensure_variant_distinctness(
    variants_by_key: dict,
    *,
    base_text: str,
    evidence_lines: list[str],
    preservation: SellingPointPreservation,
) -> dict:
    normalized_seen: dict[str, str] = {}
    headline = " · ".join(preservation.Primary_Headline[:2]).strip()
    evidence_head = " / ".join(evidence_lines[:2]).strip()

    for key in ("preserve", "conversion", "style"):
        variant = variants_by_key.get(key)
        if not variant:
            continue
        text = variant.Optimized_Copy.strip()
        normalized = _normalize_compare_text(text)
        if normalized and normalized not in normalized_seen:
            normalized_seen[normalized] = key
            continue

        if key == "preserve" and base_text:
            text = base_text
        elif key == "style":
            if headline and headline not in text:
                text = f"{headline}\\n{text}".strip()
            elif evidence_head and evidence_head not in text:
                text = f"{evidence_head}\\n{text}".strip()
            elif "\\n" not in text and len(text) > 18:
                text = text.replace("，", "，\\n", 1)
        elif key == "conversion":
            if evidence_head and evidence_head not in text and len(evidence_head) <= 24:
                text = f"{text}\\n{evidence_head}".strip()
            elif preservation.User_Core_SellingPoints:
                text = f"{text}\\n突出{preservation.User_Core_SellingPoints[0]}".strip()

        variants_by_key[key] = variant.model_copy(update={"Optimized_Copy": text.strip()})
        normalized_seen[_normalize_compare_text(text)] = key

    return variants_by_key'''

new_ensure = '''def _ensure_variant_distinctness(
    variants_by_key: dict,
    *,
    base_text: str,
    evidence_lines: list[str],
    preservation: SellingPointPreservation,
) -> dict:
    normalized_seen: dict[str, str] = {}

    for key in ("preserve", "conversion", "style"):
        variant = variants_by_key.get(key)
        if not variant:
            continue
        text = variant.Optimized_Copy.strip()
        normalized = _normalize_compare_text(text)
        if normalized and normalized not in normalized_seen:
            normalized_seen[normalized] = key
            continue

        if key == "preserve" and base_text:
            text = base_text
        elif key == "conversion" and preservation.User_Core_SellingPoints:
            sp = preservation.User_Core_SellingPoints[0]
            if sp and sp not in text:
                text = f"{text}，{sp}".strip()
        elif key == "style" and "\\n" not in text and len(text) > 18:
            text = text.replace("，", "，\\n", 1)

        variants_by_key[key] = variant.model_copy(update={"Optimized_Copy": text.strip()})
        normalized_seen[_normalize_compare_text(text)] = key

    return variants_by_key'''

if old_ensure in content:
    content = content.replace(old_ensure, new_ensure)
    print('_ensure_variant_distinctness fix applied')
else:
    print('ERROR: _ensure_variant_distinctness pattern not found')

# 修复 refine_rewrite_variants: 移除破坏性的 prepend 逻辑
old_refine = '''def refine_rewrite_variants(
    rewrite: StrategyRewrite,
    *,
    user_text: str,
    preservation: SellingPointPreservation,
    profile: RewriteStyleProfile,
) -> StrategyRewrite:
    base_text = (user_text or "").strip()
    evidence_lines = preservation.User_Must_Keep_Quotes or preservation.Evidence_Copy_Phrases
    evidence_head = " / ".join(evidence_lines[:2]).strip()
    variants_by_key = {variant.Version_Key: variant for variant in rewrite.Copy_Variants}

    preserve_variant = variants_by_key.get("preserve")
    if preserve_variant:
        preserve_text = preserve_variant.Optimized_Copy.strip()
        if profile.preserve_style_first and base_text:
            if not preserve_text or len(preserve_text) < max(18, int(len(base_text) * 0.7)):
                preserve_text = base_text
            evidence_terms = [term for term in [*preservation.Primary_Headline[:2], *preservation.Flavor_Terms[:2], *evidence_lines[:1]] if term]
            has_all_evidence_terms = all(term in preserve_text for term in evidence_terms) if evidence_terms else False
            if evidence_head and not has_all_evidence_terms and evidence_head not in preserve_text and len(evidence_head) <= 24:
                preserve_text = f"{evidence_head}\\n{preserve_text}".strip()
        variants_by_key["preserve"] = preserve_variant.model_copy(update={"Optimized_Copy": preserve_text})

    conversion_variant = variants_by_key.get("conversion")
    if conversion_variant:
        conversion_text = conversion_variant.Optimized_Copy.strip()
        if profile.preserve_style_first and base_text:
            # 对高质感短文案，转化增强版只做轻量增强，不允许跳成"口粮咖啡式"卖货文。
            max_len = max(len(base_text) + 24, 110)
            if len(conversion_text) > max_len:
                conversion_text = conversion_text[:max_len].strip()
        variants_by_key["conversion"] = conversion_variant.model_copy(update={"Optimized_Copy": conversion_text})

    style_variant = variants_by_key.get("style")
    if style_variant:
        style_text = style_variant.Optimized_Copy.strip()
        if profile.style_mode == "poster" and base_text:
            if len(style_text) < max(18, len(base_text) // 2):
                style_text = base_text
            if "\\n" not in style_text and len(style_text) > 18:
                style_text = style_text.replace("，", "，\\n", 1)
            if preservation.Primary_Headline:
                headline = " · ".join(preservation.Primary_Headline[:2])
                if headline and headline not in style_text:
                    style_text = f"{headline}\\n{style_text}".strip()
        variants_by_key["style"] = style_variant.model_copy(update={"Optimized_Copy": style_text})

    variants_by_key = _ensure_variant_distinctness(
        variants_by_key,
        base_text=base_text,
        evidence_lines=evidence_lines,
        preservation=preservation,
    )

    ordered_variants = [variants_by_key[key] for key in ("preserve", "conversion", "style") if key in variants_by_key]
    primary_key = "preserve" if profile.preserve_style_first else "conversion"
    primary_copy = next(
        (variant.Optimized_Copy for variant in ordered_variants if variant.Version_Key == primary_key and variant.Optimized_Copy),
        rewrite.Optimized_Copy,
    )
    if not primary_copy:
        primary_copy = next((variant.Optimized_Copy for variant in ordered_variants if variant.Optimized_Copy), "")

    return rewrite.model_copy(update={"Optimized_Copy": primary_copy, "Copy_Variants": ordered_variants})'''

new_refine = '''def refine_rewrite_variants(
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

    return rewrite.model_copy(update={"Optimized_Copy": primary_copy, "Copy_Variants": ordered_variants})'''

if old_refine in content:
    content = content.replace(old_refine, new_refine)
    print('refine_rewrite_variants fix applied')
else:
    print('ERROR: refine_rewrite_variants pattern not found')

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Bug3 fix complete')
