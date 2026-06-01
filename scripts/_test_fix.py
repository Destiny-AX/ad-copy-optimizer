"""测试修复后的优化效果"""
import json
import urllib.request

data = json.dumps({
    "Vertical_Id": "jd_drip_coffee",
    "User_Text": "深度烘焙·带来醇厚滋味\n瑞幸专业团队定制烘焙曲线,激发浓郁香气\n猫猫从不心急,因为精心烘焙的时间\n会给出美味的答案"
}).encode("utf-8")

req = urllib.request.Request(
    "http://localhost:8000/api/v1/optimize",
    data=data,
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req, timeout=300) as r:
    resp = json.loads(r.read().decode("utf-8"))

print("=== ORIGINAL ===")
print("深度烘焙·带来醇厚滋味")
print("瑞幸专业团队定制烘焙曲线,激发浓郁香气")
print("猫猫从不心急,因为精心烘焙的时间")
print("会给出美味的答案")
print()
print("=== OPTIMIZED (primary) ===")
print(resp.get("Optimized_Copy", "N/A"))
print()

for v in resp.get("Copy_Variants", []):
    vk = v.get("Version_Key", "?")
    vn = v.get("Version_Name", "?")
    vc = v.get("Optimized_Copy", "N/A")
    print(f"--- {vk} ({vn}) ---")
    print(vc)
    print()

print("Missing_PainPoint:", resp.get("Missing_PainPoint", []))
print("Missing_SellingPoint:", resp.get("Missing_SellingPoint", []))
print("Missing_Emotion:", resp.get("Missing_Emotion", []))

sp = resp.get("Selling_Point_Preservation", {})
print("Coverage:", sp.get("Preservation_Coverage", "N/A"))
