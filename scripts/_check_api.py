"""API 功能健康检查"""
import json
import urllib.request
import time

data = json.dumps({
    "Vertical_Id": "jd_perfume",
    "User_Text": "将挚爱香氛化作精巧易携的随行饰品\n无论何处,都能让你置身迷人香气之中"
}).encode("utf-8")

print(">>> 发送优化请求...")
ts = time.perf_counter()
req = urllib.request.Request(
    "http://127.0.0.1:8000/api/v1/optimize",
    data=data,
    headers={"Content-Type": "application/json"}
)
with urllib.request.urlopen(req, timeout=300) as r:
    resp = json.loads(r.read().decode("utf-8"))
elapsed = time.perf_counter() - ts

opt = resp.get("Optimized_Copy", "")
print(f">>> 耗时: {elapsed:.1f}s")
print(f">>> 主文案长度: {len(opt)} 字")
print(f">>> 优化后主文案:")
print(opt)
print()

variants = resp.get("Copy_Variants", [])
print(f">>> 变体数量: {len(variants)}")
has_duplicate = False
for v in variants:
    vk = v.get("Version_Key", "?")
    vn = v.get("Version_Name", "?")
    vc = (v.get("Optimized_Copy") or "")[:100].replace("\n", " | ")
    print(f"    [{vk}] {vn}: {vc}...")

    vc_full = v.get("Optimized_Copy", "")
    lines = [l.strip() for l in vc_full.split("\n") if l.strip()]
    seen = set()
    for line in lines:
        if line in seen:
            has_duplicate = True
            print(f"    ❌ 重复行: \"{line[:50]}...\"")
        seen.add(line)

if not has_duplicate:
    print(f"    ✅ 无文本重复")
else:
    print(f"    ❌ 有文本重复问题!")

pain = resp.get("Missing_PainPoint", [])
sp = resp.get("Missing_SellingPoint", [])
emo = resp.get("Missing_Emotion", [])
has_gap = any([pain, sp, emo])
print(f">>> 缺失痛点: {pain}")
print(f">>> 缺失卖点: {sp}")
print(f">>> 缺失情绪: {emo}")
if has_gap:
    print(f"    ✅ 缺口注入正常工作（非空）")
else:
    print(f"    ⚠️  缺口注入可能有问题（全部为空）")

preservation = resp.get("Selling_Point_Preservation", {})
print(f">>> 卖点覆盖率: {preservation.get('Preservation_Coverage', 'N/A')}")
print(f">>> 缺失卖点(rewrite后): {preservation.get('Missing_SellingPoints_After_Rewrite', [])}")

errors = []
if not opt:
    errors.append("主文案为空")
if not variants:
    errors.append("无变体")
if len(variants) < 3:
    errors.append(f"变体数量不足(期望3,实际{len(variants)})")

if errors:
    print(f"\n❌ 存在问题: {'; '.join(errors)}")
else:
    print(f"\n✅ API 功能测试全部通过")
