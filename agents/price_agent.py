from mock_burger_db import MOCK_BURGER_DB
from typing import Dict, Any
import logging
from pydantic import ValidationError
from agent_base import Agent, AgentTrace, BurgerContext

logger = logging.getLogger("burger_store_agent")

def price_agent_func(context: Dict[str, Any], agents=None, trace=None):
    try:
        logger.info(f"[PriceAgent] Context: {context}")
        burgers = MOCK_BURGER_DB["burgers"]
        if context.get("cheapest"):
            cheapest = min([b for b in burgers if b["available"]], key=lambda x: x["price"])
            result = {"cheapest": f"{cheapest['name']} - ${cheapest['price']}"}
        else:
            first = next((b for b in burgers if b["available"]), None)
            result = {"price": f"${first['price']}" if first else "N/A"}
        if context.get("want_offer") and agents:
            offers = agents["offer"].handle(context, agents, trace)
            result["offers"] = offers.get("offers")
            logger.info(f"[PriceAgent] Called OfferAgent for offers: {result['offers']}")
        if trace is not None:
            trace.append(AgentTrace(agent="PriceAgent", context=context, response=result).dict())
        return result
    except Exception as e:
        logger.error(f"[PriceAgent] Error: {e}")
        if trace is not None:
            trace.append(AgentTrace(agent="PriceAgent", context=context, response={}, error=str(e)).dict())
        return {"error": str(e)}

class PriceAgent(Agent):
    def __init__(self):
        super().__init__("PriceAgent")
    def handle(self, context, agents=None, trace=None):
        try:
            validated_context = BurgerContext(**context).dict()
        except ValidationError as e:
            logger.error(f"[PriceAgent] Context validation error: {e}")
            if trace is not None:
                trace.append(AgentTrace(agent=self.name, context=context, response={}, error=str(e)).dict())
            return {"error": str(e)}
        return price_agent_func(validated_context, agents, trace)
