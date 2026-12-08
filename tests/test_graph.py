import pytest
from src.graph.workflow import build_graph
from langgraph.types import Command

def test_s1_auto_issue():
    app = build_graph()
    config = {"configurable": {"thread_id": "s1"}}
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

    final_state = app.invoke(initial_state, config)
    assert final_state['autonomy_tier'] == "AUTO_ISSUE"
    assert final_state['po_id'] is not None
    assert final_state['notification_sent'] is True

def test_s2_draft_hitl():
    app = build_graph()
    config = {"configurable": {"thread_id": "s2"}}
    initial_state = {
        "sku": "SKU-456",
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

    # 1. Run until interrupt
    # In langgraph, invoke() will run until it hits an interrupt
    # We need to check if it's actually paused
    state = app.invoke(initial_state, config)

    # For DRAFT, it should be interrupted at "human_approval"
    # We can verify this by checking the thread state
    snapshot = app.get_state(config)
    assert snapshot.next == ("human_approval",)
    assert state['autonomy_tier'] == "DRAFT"
    assert state['po_id'] is None

    # 2. Resume with approval
    # We use Command(resume=...) to push the state and continue
    app.invoke(Command(resume={"human_approved": True}), config)

    final_state = app.get_state(config).values
    assert final_state['po_id'] is not None
    assert final_state['notification_sent'] is True

def test_s4_suppress():
    app = build_graph()
    config = {"configurable": {"thread_id": "s4"}}
    initial_state = {
        "sku": "SKU-212",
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

    final_state = app.invoke(initial_state, config)
    assert final_state['autonomy_tier'] == "SUPPRESS"
    assert final_state['po_id'] is None
    assert final_state['notification_sent'] is True
