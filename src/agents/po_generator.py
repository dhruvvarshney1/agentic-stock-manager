from sqlalchemy import create_engine, insert
from src.db.models import BlueYonderPO
from src.graph.state import AgentState
from datetime import date
from typing import Dict
from src.utils.logger import log_event

engine = create_engine("sqlite:///poc.db")

def po_generator_run(state: AgentState) -> Dict:
    tier = state['autonomy_tier']
    human_approved = state.get('human_approved', False)
    sku = state['sku']
    vendor = state['recommended_vendor']
    qty = state['forecasted_qty']

    can_write = (tier == "AUTO_ISSUE") or (tier == "DRAFT" and human_approved)

    if not can_write:
        msg = f"PO Generator: Write blocked. Tier {tier}, HumanApproved {human_approved}"
        log_event("PO_GENERATOR_BLOCK", sku, msg)
        return {
            "po_id": None,
            "audit_trail": state['audit_trail'] + [msg]
        }

    with engine.connect() as conn:
        stmt = insert(BlueYonderPO).values(
            sku=sku,
            vendor_id=vendor,
            qty=qty,
            order_date=date.today(),
            status='OPEN'
        )
        result = conn.execute(stmt)
        conn.commit()
        po_id = result.inserted_primary_key[0]

    msg = f"PO Generator: Successfully wrote PO #{po_id} for {sku}"
    log_event("PO_GENERATOR_SUCCESS", sku, msg)

    return {
        "po_id": po_id,
        "audit_trail": state['audit_trail'] + [msg]
    }
