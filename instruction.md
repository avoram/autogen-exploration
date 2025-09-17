🚀 Goal

Create an online burger store agentic system using Microsoft AutoGen.
	•	Users place orders with different contexts and constraints.
	•	The system should replicate a MACD-counter human workflow, where a Planner agent interprets requests and orchestrates multiple autonomous sub-agents dynamically.

⸻

1. Setup Environment
	1.	Create a new Python project with a virtual environment.
	2.	Install the correct Microsoft AutoGen packages:
    pip install -U "autogen-agentchat" "autogen-ext[openai]"
    pip install -U "autogenstudio"

⸻

2. Project File
	1.	Create a Python file (e.g., burger_store_agent.py).
	2.	Define five main agents:
	•	Planner / Agentic Gateway → receives user requests and guides workflow dynamically.
	•	InventoryAgent → checks burger ingredients, patty type, dietary restrictions, and availability.
	•	OfferAgent → returns available offers and discounts, filters by user constraints.
	•	PriceAgent → filters burgers by price, returns cheapest options.
	•	HistoryAgent → analyzes the user’s past orders and suggests personalized options.
	•	RecommendationAgent → combines data from other agents to create the final suggestion/order.

⸻

3. Dynamic Workflow
	•	The Planner agent must:
	1.	Analyze the user request context.
	2.	Select which sub-agents to call dynamically based on context.
	3.	Pass context to sub-agents, allowing them to reason autonomously.
	•	Example user requests (clear boundaries, no mixing):
	1.	Strict custom order → “I want a veg burger with extra cheese and this stuffing.”
	•	Focus: full customization, ignore offers.
	2.	Cheapest + offers → “List all cheapest burgers with best offers; I will pick.”
	•	Focus: filter by price + offers, pick from suggestions.
	3.	Strict veggie + patty soft → “I am strict veggie; patty must be soft; suggest veg options only.”
	•	Focus: dietary restrictions + ingredient constraints.
	4.	Repeat last order → “Give me my last order.”
	•	Focus: history-based suggestion.
	5.	Mixed constraints → “I want this burger with extra cheese, patty soft, no mayonnaise.”
	•	Focus: ingredient constraints + customization.
	6.	Additional variations → combinations of dietary constraints, price sensitivity, ingredient availability, and personalization.

⸻

4. Console Output
	•	Print conversation flow between agents for each user request.
	•	Show: which agent was called, what data it returned, and how Planner combined it.
	•	Output must demonstrate dynamic decision-making for each request type.

⸻

5. Notes / Guidelines
	•	Planner agent = guiding orchestrator, not a rigid router.
	•	Each sub-agent = autonomous in its domain, can reason with the context it receives.
	•	Mock data for ingredients, offers, prices, and order history is fine.
	•	Paths are dynamic per user request, but agents operate predictably in their domain.
	•	Boundaries must remain clear per request type: strict orders, price-based filtering, dietary restrictions, history-based suggestions.