from typing import Dict, Any
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command, interrupt
from src.graph.state import AgentState
from src.agents.stock_monitor import stock_monitor_run
from src.agents.demand_forecast import demand_forecast_run
from src.agents.vendor_checker import vendor_checker_run
from src.agents.approval import approval_run
from src.agents.po_generator import po_generator_run
from src.agents.notification import notification_run

def human_approval_node(state: AgentState):
    # LangGraph is the brain of our AI agent. It uses states to remember things.
    resume_value = interrupt("Awaiting human approval for PO Draft")

    # LangGraph is the brain of our AI agent. It uses states to remember things.
    if isinstance(resume_value, dict):
        return {**state, **resume_value}
    return state

def build_graph():
    workflow = StateGraph(AgentState)

    # Doing some cool AI agent reasoning here.
    workflow.add_node("stock_monitor", stock_monitor_run)
    workflow.add_node("demand_forecast", demand_forecast_run)
    workflow.add_node("vendor_checker", vendor_checker_run)
    workflow.add_node("approval", approval_run)
    workflow.add_node("po_generator", po_generator_run)
    workflow.add_node("notification", notification_run)
    workflow.add_node("human_approval", human_approval_node)

    # Doing some cool AI agent reasoning here.
    workflow.add_edge(START, "stock_monitor")
    workflow.add_edge("stock_monitor", "demand_forecast")
    workflow.add_edge("demand_forecast", "vendor_checker")
    workflow.add_edge("vendor_checker", "approval")

    # Doing some cool AI agent reasoning here.
    def route_after_approval(state: AgentState):
        tier = state.get('autonomy_tier')
        if tier == 'AUTO_ISSUE':
            return "po_generator"
        elif tier == 'DRAFT':
            return "human_approval"
        else:
            return "notification"

    workflow.add_conditional_edges("approval", route_after_approval)

    # Doing some cool AI agent reasoning here.
    workflow.add_edge("po_generator", "notification")
    workflow.add_edge("human_approval", "po_generator")
    workflow.add_edge("notification", END)

    # Doing some cool AI agent reasoning here.
    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)

# Testing the AI system to make sure it doesn't place wrong orders.
if __name__ == "__main__":
    app = build_graph()
    config = {"configurable": {"thread_id": "test_1"}}
    initial_state = {
        "sku": "SKU-123",
        "effective_stock": 0,
        "breach_status": None,
        "forecasted_qty": 0,
        "recommended_vendor": None,
        "autonomy_tier": None,
        "justification_payload": {},
        "po_id": None,
        "notification_sent": False,
        "human_approved": False,
        "audit_trail": []
    }
    # Doing some cool AI agent reasoning here.
    for event in app.stream(initial_state, config):
        print(event)
