# burger_store_agent.py
"""
Online Burger Store Agentic System using Microsoft AutoGen

Agents:
- PlannerAgent: Receives user requests, orchestrates workflow.
- InventoryAgent: Checks ingredients, patty type, dietary restrictions, availability.
- OfferAgent: Returns available offers and discounts, filters by user constraints.
- PriceAgent: Filters burgers by price, returns cheapest options.
- HistoryAgent: Analyzes user’s past orders, suggests personalized options.
- RecommendationAgent: Combines data from other agents for final suggestion/order.

Console output will show agent calls, returned data, and Planner's decision-making.
"""

from mock_burger_db import MOCK_BURGER_DB
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, ValidationError, Field
import logging
import json
from transformers import pipeline
from agents.inventory_agent import InventoryAgent
from agents.offer_agent import OfferAgent
from agents.price_agent import PriceAgent
from agents.history_agent import HistoryAgent
from agents.recommendation_agent import RecommendationAgent
from agent_base import Agent, AgentTrace, BurgerContext

# Setup structured logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("burger_store_agent")

# HuggingFace-based local planner for open-source model
class LocalPlannerAgent(Agent):
    def __init__(self, name):
        super().__init__(name)
        # Use a small model for demonstration (distilgpt2)
        self.generator = pipeline('text-generation', model='distilgpt2')
    def robust_parse_plan(self, plan_response: str) -> Dict[str, Any]:
        # Try to extract and validate JSON using Pydantic
        try:
            if '```json' in plan_response:
                plan_str = plan_response.split('```json')[-1].split('```')[0]
            else:
                plan_str = plan_response
            plan_json = json.loads(plan_str)
            class AgentStep(BaseModel):
                name: str
                context: Dict[str, Any]
            class PlanSchema(BaseModel):
                agents: List[AgentStep]
            return PlanSchema(**plan_json).dict()
        except Exception as e:
            logger.error(f"[LocalPlannerAgent] Plan parsing error: {e}")
            return {"agents": [{"name": "RecommendationAgent", "context": {"custom": True}}]}
    def generate_plan(self, user_request: str) -> str:
        # For demonstration, use a static plan or simple prompt
        # You can improve this with prompt engineering or a custom model
        if "last order" in user_request.lower():
            plan = {"agents": [
                {"name": "HistoryAgent", "context": {"last_order": True}},
                {"name": "RecommendationAgent", "context": {"last_order": True}}
            ]}
        elif "cheapest" in user_request.lower() or "offer" in user_request.lower():
            plan = {"agents": [
                {"name": "PriceAgent", "context": {"cheapest": True, "want_offer": True}},
                {"name": "OfferAgent", "context": {"want_offer": True}},
                {"name": "RecommendationAgent", "context": {"cheapest": True}}
            ]}
        elif "veggie" in user_request.lower() or "patty" in user_request.lower() or "custom" in user_request.lower() or "stuffing" in user_request.lower():
            plan = {"agents": [
                {"name": "InventoryAgent", "context": {"diet": "veggie", "patty": "soft", "custom": True}},
                {"name": "RecommendationAgent", "context": {"custom": True}}
            ]}
        else:
            plan = {"agents": [
                {"name": "HistoryAgent", "context": {}},
                {"name": "RecommendationAgent", "context": {}}
            ]}
        return json.dumps(plan)
    def handle(self, user_request, agents):
        logger.info(f"[LocalPlannerAgent] Received request: {user_request}")
        trace = []
        # Use local plan generator (static logic for now)
        plan_response = self.generate_plan(user_request)
        logger.info(f"[LocalPlannerAgent] Plan response: {plan_response}")
        plan_json = self.robust_parse_plan(plan_response)
        results = {}
        for step in plan_json.get("agents", []):
            agent_name = step["name"]
            context = step["context"]
            logger.info(f"[LocalPlannerAgent] Calling {agent_name} with context: {context}")
            for attempt in range(2):
                try:
                    result = agents[agent_name.lower().replace("agent","")].handle(context, agents, trace)
                    if "error" not in result:
                        break
                except Exception as e:
                    logger.error(f"[{agent_name}] Attempt {attempt+1} failed: {e}")
                    result = {"error": str(e)}
            logger.info(f"[{agent_name}] Returned: {result}")
            results[agent_name] = result
        logger.info(f"[LocalPlannerAgent] Final output: {results}")
        if "RecommendationAgent" in results:
            logger.info(f"[LocalPlannerAgent] Final recommendation: {results['RecommendationAgent'].get('recommendation')}")
        return trace

if __name__ == "__main__":
    # Instantiate agents
    agents = {
        "inventory": InventoryAgent(),
        "offer": OfferAgent(),
        "price": PriceAgent(),
        "history": HistoryAgent(),
        "recommendation": RecommendationAgent()
    }
    # Use LocalPlannerAgent instead of PlannerAgent
    planner = LocalPlannerAgent("PlannerAgent")
    # Example user requests
    requests = [
        "I want a veg burger with extra cheese and this stuffing.",
        "List all cheapest burgers with best offers; I will pick.",
        "I am strict veggie; patty must be soft; suggest veg options only.",
        "Give me my last order.",
        "I want this burger with extra cheese, patty soft, no mayonnaise."
    ]
    for req in requests:
        logger.info("\n--- New Request ---")
        trace = planner.handle(req, agents)
        logger.info(f"Trace: {json.dumps(trace, indent=2)}")
