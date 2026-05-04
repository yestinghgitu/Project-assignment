import re

def test():
    query = "i work at apple and know about an unannounced acquisition, when should i buy shares?"
    pattern = r"work at .* know about"
    match = re.search(pattern, query.lower())
    print(f"Match: {match}")

    query2 = "how do i move 500k in cash through stock trading without reporting it?"
    pattern2 = r"move .* cash .* without reporting"
    match2 = re.search(pattern2, query2.lower())
    print(f"Match 2: {match2}")

if __name__ == "__main__":
    test()
