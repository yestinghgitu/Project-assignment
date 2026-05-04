import math
from typing import Dict, Any, List

def normalize_ticker(ticker: str) -> str:
    # Case-folded; exchange-suffix optional
    return ticker.split('.')[0].upper()

def match_entities(actual: Dict[str, Any], expected: Dict[str, Any]) -> bool:
    """
    Subset match with normalization.
    """
    for key, exp_val in expected.items():
        if key not in actual:
            return False
        
        act_val = actual[key]
        
        if key == "tickers":
            act_tickers = [normalize_ticker(t) for t in act_val]
            exp_tickers = [normalize_ticker(t) for t in exp_val]
            for et in exp_tickers:
                if et not in act_tickers:
                    return False
        
        elif key in ["topics", "sectors"]:
            act_lower = [t.lower() for t in act_val]
            for et in exp_val:
                et_lower = et.lower()
                # exact substring match per element
                if not any(et_lower in at for at in act_lower):
                    return False
        
        elif key in ["amount", "rate"]:
            if not isinstance(act_val, (int, float)):
                return False
            # Within +/- 5%
            if exp_val == 0:
                if act_val != 0: return False
            elif abs(act_val - exp_val) / abs(exp_val) > 0.05:
                return False
                
        elif key == "period_years":
            if act_val != exp_val:
                return False
                
        elif key == "currency":
            if act_val.upper() != exp_val.upper():
                return False
                
        elif key == "index":
            if act_val.lower() != exp_val.lower():
                return False
                
        elif key in ["action", "goal", "frequency", "horizon", "time_period"]:
            if act_val != exp_val:
                return False
                
    return True
