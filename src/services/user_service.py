import json
import os
from pathlib import Path
from typing import Optional
from src.models.domain import UserProfile

FIXTURES_DIR = Path(__file__).parent.parent.parent / "fixtures"

def load_user_profile(user_id: str) -> Optional[UserProfile]:
    """
    Loads a user profile from the fixtures directory.
    In a real app, this would come from a database.
    """
    users_dir = FIXTURES_DIR / "users"
    if not users_dir.exists():
        return None
        
    for path in users_dir.glob("*.json"):
        try:
            with open(path, encoding="utf-8") as f:
                user_data = json.load(f)
            if user_data.get("user_id") == user_id:
                return UserProfile(**user_data)
        except Exception:
            continue
            
    return None
