from mock_burger_db import MOCK_BURGER_DB
from typing import Dict, Any
import logging
from pydantic import ValidationError
from agent_base import Agent, AgentTrace, BurgerContext

logger = logging.getLogger("burger_store_agent")

def inventory_agent_func(context: Dict[str, Any], agents=None, trace=None):
    try:
        logger.info(f"[InventoryAgent] Context: {context}")
        burgers = MOCK_BURGER_DB["burgers"]
        available_burgers = [b for b in burgers if b["available"]]
        result = {"available": True, "burgers": available_burgers}
        if context.get("diet") == "veggie":
            veg_burgers = [b for b in available_burgers if b["patty"] in ["veg", "paneer"]]
            result["burgers"] = veg_burgers
            result["details"] = "Veg patty, cheese, stuffing available"
        if context.get("patty") == "soft":
            soft_burgers = [b for b in result["burgers"] if b["patty"] in ["paneer", "veg"]]
            result["burgers"] = soft_burgers
            result["patty"] = "soft"
        if context.get("need_price") and agents:
            price = agents["price"].handle({**context, "query": "price for veg burger"}, agents, trace)
            result["price"] = price.get("price")
            logger.info(f"[InventoryAgent] Called PriceAgent for price: {result['price']}")
        if trace is not None:
            trace.append(AgentTrace(agent="InventoryAgent", context=context, response=result).dict())
        return result
    except Exception as e:
        logger.error(f"[InventoryAgent] Error: {e}")
        if trace is not None:
            trace.append(AgentTrace(agent="InventoryAgent", context=context, response={}, error=str(e)).dict())
        return {"error": str(e)}

class InventoryAgent(Agent):
    def __init__(self):
        super().__init__("InventoryAgent")
    def handle(self, context, agents=None, trace=None):
        try:
            validated_context = BurgerContext(**context).dict()
        except ValidationError as e:
            logger.error(f"[InventoryAgent] Context validation error: {e}")
            if trace is not None:
                trace.append(AgentTrace(agent=self.name, context=context, response={}, error=str(e)).dict())
            return {"error": str(e)}
        return inventory_agent_func(validated_context, agents, trace)
