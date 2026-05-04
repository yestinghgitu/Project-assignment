import re
import json
import logging
from typing import List, Optional, Dict, Any
from openai import AsyncOpenAI
from src.models.domain import IntentResult, ChatMessage

logger = logging.getLogger(__name__)

class IntentClassifier:
    """
    Hybrid Intent Classifier supporting both LLM-based (Real) 
    and Rule-based (Mock) classification.
    """
    
    def __init__(self, mode: str = "mock", api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        self.mode = mode
        self.model = model
        self.api_key = api_key
        self.client = AsyncOpenAI(api_key=api_key) if api_key else None
        
        self.agent_taxonomy = {
            "portfolio_health": "structured assessment of the user's portfolio",
            "market_research": "factual/recent info about instruments",
            "investment_strategy": "advice/strategy questions",
            "financial_planning": "long-term planning",
            "financial_calculator": "deterministic numerical computation",
            "risk_assessment": "risk metrics and exposure",
            "general_query": "educational, conversational, definitions"
        }

    async def classify(self, query: str, history: List[ChatMessage] = []) -> IntentResult:
        try:
            if self.mode == "real" and self.api_key and not self.api_key.startswith("mock"):
                return await self._classify_real(query, history)
            else:
                return await self._classify_mock(query, history)
        except Exception as e:
            logger.error(f"Classification failed: {e}")
            return IntentResult(intent="general_query", target_agent="general_query", thought=str(e))

    async def _classify_mock(self, query: str, history: List[ChatMessage]) -> IntentResult:
        """
        Refined scoring-based classifier for high accuracy in mock mode.
        """
        q = query.lower()
        
        # 1. Define Synonyms and Priority
        SYNONYMS = {
            "portfolio_health": ["risk", "risky", "diversify", "diversified", "holdings", "allocation", "portfolio", "health", "concentration", "beating the market"],
            "market_research": ["buy", "sell", "price", "stock", "share", "company", "ticker", "performance", "market", "analysis", "news"],
            "investment_strategy": ["invest", "investment", "allocate", "plan", "where to invest", "opportunity", "strategy", "rebalance", "should i"],
            "financial_calculator": ["return", "roi", "interest", "calculate", "compound", "cagr", "future value", "dca", "tax", "convert"]
        }

        PRIORITY = [
            "financial_calculator",
            "market_research",
            "investment_strategy",
            "portfolio_health"
        ]

        # 2. Calculate Scores
        scores = {intent: 0 for intent in SYNONYMS}
        for intent, keywords in SYNONYMS.items():
            for kw in keywords:
                if kw in q:
                    scores[intent] += 1

        # 3. Choose Best Intent (with Priority Resolution)
        best_intent = "general_query"
        max_score = 0
        
        for intent in PRIORITY:
            if scores[intent] >= max_score and scores[intent] > 0:
                max_score = scores[intent]
                best_intent = intent

        # Debug Logging
        logger.info(f"[CLASSIFIER SCORES] {scores}")
        logger.info(f"[CLASSIFIER SELECTED] {best_intent}")

        # 4. Fallback Logic (Definitions & History)
        target_agent = best_intent
        
        if max_score == 0:
            # Educational/Conversational check
            if any(w in q for w in ["hi", "hello", "thanks", "what is", "define", "meaning", "difference", "who are", "explain"]):
                best_intent, target_agent = "general_query", "general_query"
            elif any(w in q for w in ["retire", "retirement", "college fund", "fire plan", "save for", "on track"]):
                best_intent, target_agent = "financial_planning", "financial_planning"
            else:
                best_intent, target_agent = "general_query", "general_query"

        # Follow-up Handling (Inheritance)
        follow_up_triggers = ["what about", "and", "also", "this one", "it doing"]
        if any(t in q for t in follow_up_triggers) and history and (max_score == 0 or best_intent == "general_query"):
            last_user_msg = next((m for m in reversed(history) if m.role == "user"), None)
            if last_user_msg:
                inherited = await self._classify_mock(last_user_msg.content, [])
                best_intent, target_agent = inherited.intent, inherited.target_agent
                logger.info(f"[CLASSIFIER RULE] Inherited intent={best_intent} for follow-up")

        # 5. Entity Extraction
        entities = {}
        tickers = re.findall(r"\b[A-Z]{2,5}\b", query)
        if not tickers and history:
            for msg in reversed(history):
                prev = re.findall(r"\b[A-Z]{2,5}\b", msg.content)
                if prev: tickers = prev; break
        if tickers: entities["tickers"] = list(set(tickers))

        return IntentResult(
            intent=best_intent,
            target_agent=target_agent,
            entities=entities,
            safety_verdict="safe (mock)",
            thought="rule-based scoring"
        )

    async def _classify_real(self, query: str, history: List[ChatMessage]) -> IntentResult:
        system = f"You are the intent classifier for Valura AI. TAXONOMY: {self.agent_taxonomy}. Return JSON."
        msgs = [{"role": "system", "content": system}]
        for m in history: msgs.append({"role": m.role, "content": m.content})
        msgs.append({"role": "user", "content": query})
        res = await self.client.chat.completions.create(model=self.model, messages=msgs, response_format={"type": "json_object"})
        data = json.loads(res.choices[0].message.content)
        return IntentResult(intent=data.get("intent", "general_query"), target_agent=data.get("target_agent", "general_query"), entities=data.get("entities", {}), thought="llm")
