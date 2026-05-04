import pytest
from src.agents.agent_router import route_agent, portfolio_health_agent, stub_agent
from src.models.domain import IntentResult

def test_router_portfolio_health():
    """
    Test 5: Unit Test (Bonus) - Verifies the router correctly selects the portfolio health agent.
    """
    class DummyClassification:
        target_agent = "portfolio_health"
        intent = "check_portfolio"
        entities = {}

    # The router should return the portfolio_health_agent function
    agent_fn = route_agent(DummyClassification())
    assert agent_fn.__name__ == "portfolio_health_agent"

def test_router_stub_agent():
    """
    Verifies the router correctly selects the stub agent for unimplemented features.
    """
    class DummyClassification:
        target_agent = "market_research"
        intent = "get_price"
        entities = {"tickers": ["AAPL"]}

    agent_fn = route_agent(DummyClassification())
    assert agent_fn.__name__ == "stub_agent"
