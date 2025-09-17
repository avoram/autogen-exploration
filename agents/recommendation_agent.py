from mock_burger_db import MOCK_BURGER_DB
from typing import Dict, Any
import logging
from pydantic import ValidationError
from agent_base import Agent, AgentTrace, BurgerContext

logger = logging.getLogger("burger_store_agent")

def recommendation_agent_func(context: Dict[str, Any], agents=None, trace=None):
    try:
        logger.info(f"[RecommendationAgent] Context: {context}")
        burgers = MOCK_BURGER_DB["burgers"]
        if not context.get("inventory") and agents:
            inventory = agents["inventory"].handle(context, agents, trace)
            context["inventory"] = inventory
            logger.info(f"[RecommendationAgent] Called InventoryAgent for inventory: {inventory}")
        if context.get("custom"):
            rec = next((b for b in burgers if b["available"] and b["patty"] in ["veg", "paneer"] and b["cheese"] and b["stuffing"]), None)
            result = {"recommendation": f"{rec['name']} with extra cheese and stuffing" if rec else "Veg burger with extra cheese and stuffing"}
        elif context.get("cheapest"):
            cheapest = min([b for b in burgers if b["available"]], key=lambda x: x["price"])
            result = {"recommendation": f"{cheapest['name']} - ${cheapest['price']}"}
        elif context.get("last_order"):
            last = MOCK_BURGER_DB["history"][-1]["order"] if MOCK_BURGER_DB["history"] else "Veg burger with cheese"
            result = {"recommendation": last}
        else:
            first = next((b for b in burgers if b["available"]), None)
            result = {"recommendation": f"{first['name']} with extra cheese" if first else "Veg burger with extra cheese"}
        if trace is not None:
            trace.append(AgentTrace(agent="RecommendationAgent", context=context, response=result).dict())
        return result
    except Exception as e:
        logger.error(f"[RecommendationAgent] Error: {e}")
        if trace is not None:
            trace.append(AgentTrace(agent="RecommendationAgent", context=context, response={}, error=str(e)).dict())
        return {"error": str(e)}

class RecommendationAgent(Agent):
    def __init__(self):
        super().__init__("RecommendationAgent")
    def handle(self, context, agents=None, trace=None):
        try:
            validated_context = BurgerContext(**context).dict()
        except ValidationError as e:
            logger.error(f"[RecommendationAgent] Context validation error: {e}")
            if trace is not None:
                trace.append(AgentTrace(agent=self.name, context=context, response={}, error=str(e)).dict())
            return {"error": str(e)}
        return recommendation_agent_func(validated_context, agents, trace)
