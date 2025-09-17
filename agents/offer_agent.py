from mock_burger_db import MOCK_BURGER_DB
from typing import Dict, Any
import logging
from pydantic import ValidationError
from agent_base import Agent, AgentTrace, BurgerContext

logger = logging.getLogger("burger_store_agent")

def offer_agent_func(context: Dict[str, Any], agents=None, trace=None):
    try:
        logger.info(f"[OfferAgent] Context: {context}")
        offers = []
        burgers = MOCK_BURGER_DB["burgers"]
        for b in burgers:
            if b["available"] and b["offers"]:
                offers.extend(b["offers"])
        if context.get("want_offer"):
            pass
        if not context.get("inventory") and agents:
            inventory = agents["inventory"].handle(context, agents, trace)
            context["inventory"] = inventory
            logger.info(f"[OfferAgent] Called InventoryAgent for inventory: {inventory}")
        result = {"offers": offers}
        if trace is not None:
            trace.append(AgentTrace(agent="OfferAgent", context=context, response=result).dict())
        return result
    except Exception as e:
        logger.error(f"[OfferAgent] Error: {e}")
        if trace is not None:
            trace.append(AgentTrace(agent="OfferAgent", context=context, response={}, error=str(e)).dict())
        return {"error": str(e)}

class OfferAgent(Agent):
    def __init__(self):
        super().__init__("OfferAgent")
    def handle(self, context, agents=None, trace=None):
        try:
            validated_context = BurgerContext(**context).dict()
        except ValidationError as e:
            logger.error(f"[OfferAgent] Context validation error: {e}")
            if trace is not None:
                trace.append(AgentTrace(agent=self.name, context=context, response={}, error=str(e)).dict())
            return {"error": str(e)}
        return offer_agent_func(validated_context, agents, trace)
