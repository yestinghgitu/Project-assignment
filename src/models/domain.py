from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import date

class KYCStatus(BaseModel):
    status: str

class Position(BaseModel):
    ticker: str
    exchange: Optional[str] = None
    quantity: float
    avg_cost: float
    currency: str
    purchased_at: Optional[date] = None

class UserPreferences(BaseModel):
    preferred_benchmark: Optional[str] = None
    reporting_currency: Optional[str] = None

class UserProfile(BaseModel):
    user_id: str
    name: str
    age: int
    country: str
    base_currency: str
    kyc: KYCStatus
    risk_profile: str
    positions: List[Position] = []
    preferences: Optional[UserPreferences] = None

class IntentResult(BaseModel):
    intent: str
    entities: Dict[str, Any] = {}
    target_agent: str
    safety_verdict: Optional[str] = None
    thought: Optional[str] = None

class ConcentrationRisk(BaseModel):
    top_position_pct: float
    top_3_positions_pct: float
    flag: str

class PerformanceMetrics(BaseModel):
    total_return_pct: float
    annualized_return_pct: float

class BenchmarkComparison(BaseModel):
    benchmark: str
    portfolio_return_pct: float
    benchmark_return_pct: float
    alpha_pct: float

class Observation(BaseModel):
    severity: str
    text: str

class PortfolioHealthResponse(BaseModel):
    concentration_risk: ConcentrationRisk
    performance: PerformanceMetrics
    benchmark_comparison: BenchmarkComparison
    observations: List[Observation]
    disclaimer: str

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatSession(BaseModel):
    session_id: str
    user_id: str
    history: List[ChatMessage] = []
