import logging
from typing import Any, Dict, List, Optional, Callable
from src.models.domain import IntentResult, UserProfile, ChatMessage
from src.agents.portfolio_health import run_portfolio_health_agent

logger = logging.getLogger(__name__)

async def stub_agent(classification: IntentResult, user_profile: Optional[UserProfile] = None, history: Optional[List[ChatMessage]] = None) -> Dict[str, Any]:
    """
    Fallback agent for features not yet implemented.
    Returns a structured 'not implemented' response.
    """
    return {
        "intent": classification.intent,
        "entities": classification.entities,
        "agent": classification.target_agent,
        "message": "This agent is not implemented in this build."
    }

async def portfolio_health_agent(classification: IntentResult, user_profile: Optional[UserProfile] = None, history: Optional[List[ChatMessage]] = None) -> Dict[str, Any]:
    """
    Portfolio Health Agent implementation.
    """
    if not user_profile:
        return {
            "agent": "portfolio_health",
            "message": "Portfolio health analysis requires a user profile (positions).",
            "error": "Missing user profile"
        }
    
    # Executes the core health agent logic
    response = await run_portfolio_health_agent(user_profile)
    return response.model_dump()

def route_agent(classification: IntentResult) -> Callable:
    """
    The central agent router. 
    Determines which specialist agent should handle the classified intent.
    """
    # Strong logs as requested in Reference Implementation
    print("\n>>> ROUTER CALLED")
    print(f"--> Routing to: {classification.target_agent}")
    
    logger.info(f"[Router] Target agent: {classification.target_agent}")

    if classification.target_agent == "portfolio_health":
        return portfolio_health_agent
    else:
        # For all other agents in the taxonomy, we return the stub agent
        return stub_agent

async def execute_agent(
    classification: IntentResult, 
    user_profile: Optional[UserProfile] = None, 
    session_history: Optional[List[ChatMessage]] = None
) -> Dict[str, Any]:
    """
    Helper to route and execute an agent in one flow.
    Matches the 'How to CONNECT' pattern.
    """
    agent_fn = route_agent(classification)
    
    return await agent_fn(
        classification=classification,
        user_profile=user_profile,
        history=session_history or []
    )
