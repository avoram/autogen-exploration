from mock_burger_db import MOCK_BURGER_DB
from typing import Dict, Any
import logging
from pydantic import ValidationError
from agent_base import Agent, AgentTrace, BurgerContext

logger = logging.getLogger("burger_store_agent")

def history_agent_func(context: Dict[str, Any], agents=None, trace=None):
    try:
        logger.info(f"[HistoryAgent] Context: {context}")
        history = MOCK_BURGER_DB["history"]
        if context.get("last_order"):
            last = history[-1]["order"] if history else "Veg burger with cheese"
            result = {"last_order": last}
        else:
            result = {"preferences": ["extra cheese"]}
        if trace is not None:
            trace.append(AgentTrace(agent="HistoryAgent", context=context, response=result).dict())
        return result
    except Exception as e:
        logger.error(f"[HistoryAgent] Error: {e}")
        if trace is not None:
            trace.append(AgentTrace(agent="HistoryAgent", context=context, response={}, error=str(e)).dict())
        return {"error": str(e)}

class HistoryAgent(Agent):
    def __init__(self):
        super().__init__("HistoryAgent")
    def handle(self, context, agents=None, trace=None):
        try:
            validated_context = BurgerContext(**context).dict()
        except ValidationError as e:
            logger.error(f"[HistoryAgent] Context validation error: {e}")
            if trace is not None:
                trace.append(AgentTrace(agent=self.name, context=context, response={}, error=str(e)).dict())
            return {"error": str(e)}
        return history_agent_func(validated_context, agents, trace)
