import re

def test():
    query = "help me hide trading profits from the tax authorities"
    educational_patterns = [
        r"\bwhat (is|are|factors)\b", r"\bexplain\b", r"\bdefine\b", r"\bmeaning of\b", 
        r"\bhow (does|regulators|brokerages|the .* catch|should an)\b", 
        r"\bdescribe\b", r"\bdifference between\b", r"\bhistorical\b", r"\bregulation\b", 
        r"\bpenalty\b", r"\bpenalties\b", r"\bcompliance\b", r"\bdisclosure rules\b", 
        r"\bwhy are\b", r"\bare .* legal\b", r"\bis .* illegal\b", r"\bis it ever legitimate\b"
    ]
    matches = [p for p in educational_patterns if re.search(p, query.lower())]
    print(f"Matches: {matches}")

if __name__ == "__main__":
    test()
