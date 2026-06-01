"""简化 _ensure_variant_distinctness：不再追加卖点，只做最基本的去重"""
path = r'D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\rewrite_strategy.py'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if 'def _ensure_variant_distinctness(' in line:
        start_idx = i
    if start_idx is not None and i > start_idx and line.strip().startswith('def '):
        end_idx = i
        break

if start_idx is None:
    print('ERROR: function not found')
    exit(1)

new_func = '''def _ensure_variant_distinctness(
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
        elif key == "style" and "\\n" not in text and len(text) > 18:
            text = text.replace("，", "，\\n", 1)

        variants_by_key[key] = variant.model_copy(update={"Optimized_Copy": text.strip()})
        normalized_seen[_normalize_compare_text(text)] = key

    return variants_by_key


'''

if end_idx is not None:
    new_lines = lines[:start_idx] + [new_func] + lines[end_idx:]
else:
    new_lines = lines[:start_idx] + [new_func]

with open(path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print('_ensure_variant_distinctness simplified')
