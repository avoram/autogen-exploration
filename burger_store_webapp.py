from burger_store_agent import LocalPlannerAgent
from agents.inventory_agent import InventoryAgent
from agents.offer_agent import OfferAgent
from agents.price_agent import PriceAgent
from agents.history_agent import HistoryAgent
from agents.recommendation_agent import RecommendationAgent
import streamlit as st
import json

st.set_page_config(page_title="Burger Store Agentic System", layout="wide")
st.title("🍔 Burger Store Agentic System")

st.markdown("""
Interact with the burger store agentic workflow. Enter your burger request below and see the agent calls, responses, and final recommendation.
""")

# Instantiate agents
agents = {
    "inventory": InventoryAgent(),
    "offer": OfferAgent(),
    "price": PriceAgent(),
    "history": HistoryAgent(),
    "recommendation": RecommendationAgent()
}
planner = LocalPlannerAgent("PlannerAgent")

user_request = st.text_input("Enter your burger request:", "I want a veg burger with extra cheese and this stuffing.")

if st.button("Submit Request"):
    trace = planner.handle(user_request, agents)
    st.subheader("Agentic Workflow Trace")
    for step in trace:
        st.json(step)
    # Show final recommendation
    recs = [step["response"].get("recommendation") for step in trace if step["agent"] == "RecommendationAgent" and step["response"].get("recommendation")]
    if recs:
        st.success(f"Final Recommendation: {recs[-1]}")
    else:
        st.warning("No recommendation found.")
