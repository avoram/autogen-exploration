from typing import Dict, Any, List, Optional
from pydantic import BaseModel

# Trace object for observability
class AgentTrace(BaseModel):
    agent: str
    context: Dict[str, Any]
    response: Dict[str, Any]
    error: Optional[str] = None

# Standardized context schema
class BurgerContext(BaseModel):
    diet: Optional[str] = None
    patty: Optional[str] = None
    custom: Optional[bool] = None
    stuffing: Optional[str] = None
    cheese: Optional[bool] = None
    mayonnaise: Optional[bool] = None
    want_offer: Optional[bool] = None
    cheapest: Optional[bool] = None
    last_order: Optional[bool] = None
    need_price: Optional[bool] = None
    query: Optional[str] = None
    inventory: Optional[Dict[str, Any]] = None
    price: Optional[str] = None
    offers: Optional[List[str]] = None
    preferences: Optional[List[str]] = None
    recommendation: Optional[str] = None
    # Add more fields as needed

# Agent base class
class Agent:
    def __init__(self, name):
        self.name = name
    def handle(self, context, agents=None):
        raise NotImplementedError
