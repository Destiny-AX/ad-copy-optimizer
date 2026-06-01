"""稳健优化脚本 — 单条 API 调用 + 重试 + 断点续传 + 每完成一条即时写入"""
from __future__ import annotations

import csv, json, sys, time
from pathlib import Path
import urllib.request, urllib.error

RAW = Path("D:/codex_project/Copywriting_optimizer/scripts/output/survey_data/real_copy_raw.csv")
OUT = Path("D:/codex_project/Copywriting_optimizer/scripts/output/survey_data/real_copy_optimized.csv")
API = "http://localhost:8000/api/v1/optimize"
TIMEOUT = 300
FIELDS = ["sample_id","vertical_id","vertical_name","product_id","product_title","product_url","original_copy","source","optimized_copy","optimization_status"]

def load_done():
    if not OUT.exists():
        return {}
    with OUT.open("r",encoding="utf-8-sig") as f:
        return {r["sample_id"]:r for r in csv.DictReader(f)}

def save(results):
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open("w",encoding="utf-8-sig",newline="") as f:
        w = csv.DictWriter(f,fieldnames=FIELDS)
        w.writeheader()
        w.writerows(results.values())

def call(vid,text):
    data=json.dumps({"Vertical_Id":vid,"User_Text":text}).encode("utf-8")
    for a in range(3):
        try:
            req=urllib.request.Request(API,data=data,headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            if a<2:
                time.sleep(15)

def main():
    with RAW.open("r",encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    done=load_done()
    pending=[r for r in rows if r["sample_id"] not in done or done[r["sample_id"]].get("optimization_status")!="success"]
    
    if not pending:
        ok=sum(1 for v in done.values() if v.get("optimization_status")=="success")
        print(f"ALL DONE: {ok}/{len(rows)} success")
        return
    
    print(f"Total:{len(rows)} Done:{len(rows)-len(pending)} Pending:{len(pending)}")
    
    results={**done}
    for i,row in enumerate(pending):
        sid=row["sample_id"]
        print(f"\n[{sid}] {row['vertical_name']} | {row['product_title'][:50]}",flush=True)
        
        ts=time.perf_counter()
        resp=call(row["vertical_id"],row["original_copy"])
        elapsed=time.perf_counter()-ts
        
        if resp is None:
            print(f"  FAILED ({elapsed:.0f}s)")
            results[sid]={**row,"optimized_copy":"","optimization_status":"failed"}
        else:
            opt=resp.get("Optimized_Copy","")
            if not opt:
                vars=resp.get("Copy_Variants",[])
                opt=vars[0].get("Optimized_Copy","") if vars else ""
            status="success" if opt else "empty"
            preview=opt[:60].replace("\n"," ")
            print(f"  {status} ({elapsed:.0f}s) - {preview}...",flush=True)
            results[sid]={**row,"optimized_copy":opt,"optimization_status":status}
        
        save(results)
    
    ok=sum(1 for v in results.values() if v.get("optimization_status")=="success")
    print(f"\n=== DONE: {ok}/{len(rows)} ===")
    print(f"Output: {OUT}")

if __name__=="__main__":
    main()