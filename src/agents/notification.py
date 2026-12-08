from sqlalchemy import create_engine, insert
from src.db.models import Notification
from src.graph.state import AgentState
from datetime import date
from typing import Dict
from src.llm.provider import provider
from src.utils.logger import log_event

engine = create_engine("sqlite:///poc.db")

def notification_run(state: AgentState) -> Dict:
    tier = state['autonomy_tier']
    sku = state['sku']

    channels = {
        "AUTO_ISSUE": ("Slack", "Normal"),
        "DRAFT": ("Email", "High"),
        "SUPPRESS": ("Slack", "Low"),
    }

    channel, priority = channels.get(tier, ("Email", "Medium"))
    deterministic_body = f"Inventory Alert for {sku}: Action {tier} taken. Please check the audit log."

    final_body = provider.create_notification_body(tier, sku, deterministic_body)

    with engine.connect() as conn:
        stmt = insert(Notification).values(
            recipient="planner@example.com",
            body=final_body,
            sent_at=date.today(),
            tier=tier
        )
        conn.execute(stmt)
        conn.commit()

    msg = f"Notification: Sent {priority} {channel} for {sku} ({tier})"
    log_event("NOTIFICATION_EVENT", sku, msg)

    return {
        "notification_sent": True,
        "audit_trail": state['audit_trail'] + [msg]
    }
