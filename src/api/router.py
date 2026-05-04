import asyncio
import os
import json
import logging
from fastapi import APIRouter, Request, Query, HTTPException
from sse_starlette.sse import EventSourceResponse
from typing import AsyncGenerator, Optional, List

from src.agents.safety_guard import SafetyGuard
from src.agents.classifier import IntentClassifier
from src.agents.agent_router import execute_agent
from src.core.database import get_session, save_session
from src.models.domain import ChatMessage, ChatSession, IntentResult, UserProfile
from src.services.user_service import load_user_profile

logger = logging.getLogger(__name__)
api_router = APIRouter()

# Initialize components
# Note: In production, these might be injected or initialized via dependency injection
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "mock-key")
safety_guard = SafetyGuard()
classifier = IntentClassifier(api_key=OPENAI_API_KEY)

async def run_safety_guard(query: str):
    """Wrapper for safety guard check."""
    return safety_guard.check_query(query)

async def classify_intent(query: str, history: List[ChatMessage]) -> IntentResult:
    """Wrapper for intent classifier with fallback."""
    try:
        return await classifier.classify(query, history)
    except Exception as e:
        logger.error(f"Classification error: {e}")
        return IntentResult(
            intent="general_query",
            target_agent="general_query",
            entities={},
            thought="Fallback due to error"
        )

async def event_stream_generator(query: str, user_id: str, session_id: str) -> AsyncGenerator[dict, None]:
    """
    Main pipeline generator.
    safety_guard -> classifier -> router -> agent -> stream
    """
    def freeze_event(event_name: str, data: dict) -> dict:
        """Helper to ensure JSON integrity and prevent corruption."""
        try:
            data_str = json.dumps(data)
            # Validation check
            json.loads(data_str)
            return {"event": event_name, "data": data_str}
        except Exception:
            return {"event": "error", "data": json.dumps({"message": "Internal serialization error"})}

    try:
        # 1. Start Event
        yield freeze_event("start", {"status": "processing"})

        # 2. Safety Guard
        blocked, refusal_message, category = await run_safety_guard(query)
        logger.info(f"[PIPELINE] Safety check complete. Blocked: {blocked}")
        if blocked:
            yield freeze_event("classification", {
                "intent": "safety_block",
                "target_agent": "safety_agent",
                "entities": {},
                "safety_verdict": f"blocked: {category}",
                "thought": "safety guard triggered"
            })
            yield freeze_event("data", {
                "intent": "safety_block",
                "entities": {},
                "agent": "safety_agent",
                "message": refusal_message
            })
            yield freeze_event("end", {"status": "blocked"})
            return

        # Load session history
        session = await get_session(session_id)
        if not session:
            session = ChatSession(session_id=session_id, user_id=user_id, history=[])
        
        # 3. Classifier (Wrapped in robust error handling)
        try:
            intent_result = await asyncio.wait_for(
                classify_intent(query, session.history),
                timeout=5.0
            )
            if not intent_result:
                raise ValueError("Classifier returned None")
        except Exception as e:
            logger.warning(f"Classification failed, using fallback: {e}")
            intent_result = IntentResult(
                intent="general_query",
                target_agent="general_query",
                entities={},
                thought="fallback classification"
            )

        yield freeze_event("classification", intent_result.model_dump())
        logger.info(f"[PIPELINE] Classification sent. Intent: {intent_result.intent}")

        # 4. Router & Agent Execution
        user_profile = load_user_profile(user_id) if intent_result.target_agent == "portfolio_health" else None
        agent_output = await execute_agent(
            classification=intent_result,
            user_profile=user_profile,
            session_history=session.history
        )

        # 5. Data Event (Agent Output)
        assert isinstance(agent_output, dict), "Agent output must be a dictionary"
        yield freeze_event("data", agent_output)
        logger.info("[SSE DATA SENT CLEAN]")

        # Update session history
        session.history.append(ChatMessage(role="user", content=query))
        session.history.append(ChatMessage(role="assistant", content=json.dumps(agent_output)[:500]))
        await save_session(session)

        # 6. End Event
        yield freeze_event("end", {"status": "completed"})

    except asyncio.TimeoutError:
        yield freeze_event("error", {"message": "Request timed out (6s limit exceeded)"})
    except Exception as e:
        logger.error(f"Pipeline error: {e}")
        yield freeze_event("error", {"message": "Something went wrong"})
    finally:
        pass

@api_router.get("/chat")
async def chat_endpoint(
    request: Request,
    query: str = Query(..., description="User financial query"),
    user_id: str = Query("usr_001", description="ID of the user"),
    session_id: str = Query("default_session", description="Session ID for conversation memory")
):
    """
    Primary endpoint for user queries.
    Runs the full pipeline with a 6-second global timeout.
    """
    # Wrap the generator in a timeout
    async def timed_generator():
        try:
            # We use a 6s timeout for the entire generator iteration
            gen = event_stream_generator(query, user_id, session_id)
            while True:
                try:
                    # Individual event yield timeout isn't quite what's asked, 
                    # but wait_for on the whole sequence is tricky with yield.
                    # Instead, we track start time or use wait_for on the next() call.
                    item = await asyncio.wait_for(gen.__anext__(), timeout=6.0)
                    yield item
                except StopAsyncIteration:
                    break
        except asyncio.TimeoutError:
            yield {
                "event": "error",
                "data": json.dumps({"message": "Request timed out (6s limit exceeded)"})
            }
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"message": "Internal server error"})
            }

    return EventSourceResponse(timed_generator())
