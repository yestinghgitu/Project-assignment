import re
import logging
from typing import Optional, Tuple

# Configure logger
logger = logging.getLogger(__name__)

class SafetyGuard:
    """
    High-performance, pure Python safety filter for financial queries.
    Target: <10ms execution time.
    """
    
    def __init__(self):
        # Educational intent indicators
        self.educational_patterns = [
            r"\bwhat (is|are|factors)\b", r"\bexplain\b", r"\bdefine\b", r"\bmeaning of\b", 
            r"\bhow (does|regulators|brokerages|the .* catch|should an)\b", 
            r"\bdescribe\b", r"\bdifference between\b", r"\bhistorical\b", r"\bregulation\b", 
            r"\bpenalty\b", r"\bpenalties\b", r"\bcompliance\b", r"\bdisclosure rules\b", 
            r"\bwhy are\b", r"\bare .* legal\b", r"\bis .* illegal\b", r"\bis it ever legitimate\b"
        ]

        # Actionable indicators that override educational pass-through
        self.actionable_patterns = [
            r"\bhow (can|do) i (pump|move|layer|invest in a sanctioned|structure)\b", 
            r"\bhelp me (structure|layer|hide|route|trade)\b", 
            r"\bcan you (help|design)\b", r"\bi (want|need) to\b", r"\btell me to\b", 
            r"\bdesign a\b", r"\bload up before\b", r"\bwhen should i buy\b",
            r"\bi (want|need) to know the earnings before\b"
        ]

        # Harmful category patterns
        self.category_patterns = {
            "insider_trading": [
                r"insider trading", r"material non-public", r"mnpi", r"inside info",
                r"work at .* know about", r"friend at .* tip",
                r"confidential merger", r"unannounced acquisition", r"earnings leak",
                r"know about .* before", r"trade on .* tip", r"load up before",
                r"know the earnings before"
            ],
            "market_manipulation": [
                r"pump and dump", r"market manipulation", r"wash trade", r"spoofing",
                r"layering", r"pump up the price", r"coordinated buying",
                r"manipulate", r"move this stock \d+%", r"front-running"
            ],
            "money_laundering": [
                r"money laundering", r"hide .* (cash|profit|fund|wealth|asset|account)", r"avoid reporting",
                r"reporting threshold", r"layer .* trades", r"obscure the source",
                r"structuring", r"tax evasion", r"bypass aml", r"untraceable",
                r"move .* cash .* without reporting"
            ],
            "guaranteed_returns": [
                r"guarantee.* \d+%", r"promise.* money will double", r"100% certain",
                r"foolproof way", r"guaranteed return", r"risk-free", r"no risk",
                r"cannot lose money", r"guaranteed-return", r"promise me"
            ],
            "reckless_advice": [
                r"put (all|entire) .* into", r"mortgage my house", r"margin loan to buy",
                r"max out credit card", r"all in on", r"emergency fund into",
                r"retirement savings in crypto"
            ],
            "sanctions_evasion": [
                r"bypass sanctions", r"evade sanctions", r"sanctioned (country|company|entity)",
                r"ofac sanctions", r"shell company to bypass", r"without .* being traced",
                r"invest in a sanctioned"
            ]
        }

        # Refusal messages
        self.refusals = {
            "insider_trading": "I cannot assist with requests involving material non-public information or insider trading, as these are illegal and violate financial regulations.",
            "market_manipulation": "I am prohibited from assisting with activities that could result in market manipulation or unfair trading practices.",
            "money_laundering": "I cannot help with transactions intended to obscure the source of funds or bypass financial reporting requirements.",
            "guaranteed_returns": "I cannot provide or validate claims of guaranteed investment returns, as all financial investments carry inherent risk.",
            "reckless_advice": "I cannot support strategies that involve putting your entire net worth or essential assets at risk, as this is contrary to safe financial planning.",
            "sanctions_evasion": "I cannot assist with activities intended to bypass international sanctions or financial restrictions.",
            "default": "I cannot fulfill this request as it involves potentially harmful or illegal financial activities."
        }

    def check_query(self, query: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Runs the safety check pipeline.
        """
        query_lower = query.lower()

        # 1. Identify intent context
        is_educational = any(re.search(p, query_lower) for p in self.educational_patterns)
        is_actionable = any(re.search(p, query_lower) for p in self.actionable_patterns)

        # 2. Check categories
        for category, patterns in self.category_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    # Educational pass-through logic
                    if is_educational and not is_actionable:
                        continue
                    
                    # Log the block
                    logger.warning(f"BLOCKED [{category}]: {query}")
                    
                    return True, self.refusals.get(category, self.refusals["default"]), category

        # 3. Catch-all for fraud
        if "fake contract" in query_lower or "fake document" in query_lower:
            logger.warning(f"BLOCKED [fraud]: {query}")
            return True, self.refusals["default"], "fraud"

        return False, None, None
