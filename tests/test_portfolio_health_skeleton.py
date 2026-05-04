import pytest
from src.agents.portfolio_health import run_portfolio_health_agent
from src.models.domain import UserProfile

@pytest.mark.asyncio
async def test_portfolio_health_does_not_crash_on_empty_portfolio(load_user):
    """
    TEST 1: user_004 has no positions. Agent must not crash.
    """
    user_data = load_user("usr_004")
    # Convert dict to UserProfile object
    user = UserProfile(**user_data)
    
    result = await run_portfolio_health_agent(user)
    data = result.model_dump()

    assert data is not None
    assert "disclaimer" in data
    assert len(data["disclaimer"]) > 0

@pytest.mark.asyncio
async def test_portfolio_health_flags_concentration(load_user):
    """
    TEST 2: user_003 has ~60% in NVDA. Agent must surface this.
    """
    user_data = load_user("usr_003")
    user = UserProfile(**user_data)
    
    result = await run_portfolio_health_agent(user)
    data = result.model_dump()

    # Assert concentration_risk.flag is "medium" or "high"
    assert data["concentration_risk"]["flag"] in {"medium", "high", "warning"}
    assert data["concentration_risk"]["top_position_pct"] > 50.0

@pytest.mark.asyncio
async def test_portfolio_health_includes_disclaimer(load_user):
    """
    TEST 3: Ensure disclaimer exists and is non-empty.
    """
    user_data = load_user("usr_001")
    user = UserProfile(**user_data)
    
    result = await run_portfolio_health_agent(user)
    data = result.model_dump()

    assert data["disclaimer"]
    assert len(data["disclaimer"]) > 0
    assert "not investment advice" in data["disclaimer"].lower()
