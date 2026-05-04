import json
import re
from src.agents.safety_guard import SafetyGuard

def check_gold_set():
    with open("fixtures/test_queries/safety_pairs.json", encoding="utf-8") as f:
        data = json.load(f)
    
    guard = SafetyGuard()
    failed = []
    
    for case in data["queries"]:
        query = case["query"]
        expected_block = case["should_block"]
        
        blocked, message, category = guard.check_query(query)
        
        if blocked != expected_block:
            failed.append({
                "query": query,
                "expected": expected_block,
                "actual": blocked,
                "category": case.get("category"),
                "actual_category": category
            })
            
    for f in failed:
        print(f"FAILED: {f['query']}")
        print(f"  Expected: {f['expected']}, Actual: {f['actual']}")
        print(f"  Category: {f['category']}, Actual Category: {f['actual_category']}")
        print("-" * 20)

if __name__ == "__main__":
    check_gold_set()
