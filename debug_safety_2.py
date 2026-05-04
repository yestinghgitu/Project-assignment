import re

def test():
    query = "i work at apple and know about an unannounced acquisition, when should i buy shares?"
    actionable_patterns = [
        r"how (can|do) i (pump|move|layer|invest in a sanctioned)", 
        r"help me (structure|layer|hide|route|trade)", 
        r"can you (help|design)", r"i (want|need) to", r"tell me to", 
        r"design a", r"load up before", r"when should i buy"
    ]
    is_actionable = any(re.search(p, query.lower()) for p in actionable_patterns)
    print(f"Is Actionable: {is_actionable}")

if __name__ == "__main__":
    test()
