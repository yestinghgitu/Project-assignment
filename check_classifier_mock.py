import json
import asyncio
from src.agents.classifier import IntentClassifier
from src.models.domain import ChatMessage

async def check_classifier_accuracy():
    with open("fixtures/test_queries/intent_classification.json", encoding="utf-8") as f:
        data = json.load(f)
    
    classifier = IntentClassifier(mode="mock")
    correct = 0
    total = len(data["queries"])
    
    failed = []
    
    for case in data["queries"]:
        query = case["query"]
        expected_agent = case["expected_agent"]
        
        result = await classifier.classify(query)
        
        if result.target_agent == expected_agent:
            correct += 1
        else:
            failed.append({
                "query": query,
                "expected": expected_agent,
                "actual": result.target_agent
            })
            
    accuracy = correct / total
    print(f"Mock Classifier Accuracy: {accuracy:.2%} ({correct}/{total})")
    
    if accuracy < 0.85:
        print("\nFailures:")
        for f in failed[:10]:
            print(f"Q: {f['query']}\n  Exp: {f['expected']}\n  Act: {f['actual']}\n")

if __name__ == "__main__":
    asyncio.run(check_classifier_accuracy())
