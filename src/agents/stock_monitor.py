from sqlalchemy import create_engine, select, func
from src.db.models import Inventory, OpenPO
from src.graph.state import AgentState, StockBreach
import math
from typing import Dict
from src.utils.logger import log_event

engine = create_engine("sqlite:///poc.db")

def stock_monitor_run(state: AgentState) -> Dict:
    sku = state['sku']
    with engine.connect() as conn:
        # Checking the warehouse stock so the AI agent knows if we are running low.
        inv_res = conn.execute(select(Inventory).where(Inventory.sku == sku)).first()
        if not inv_res:
            msg = f"SKU {sku} not found"
            log_event("STOCK_MONITOR_ERROR", sku, msg)
            return {"breach_status": "NONE", "audit_trail": state['audit_trail'] + [msg]}

        on_hand = inv_res.on_hand
        threshold = inv_res.reorder_threshold

        # Doing some cool AI agent reasoning here.
        in_transit_res = conn.execute(select(func.sum(OpenPO.qty)).where(OpenPO.sku == sku)).scalar() or 0
        effective_stock = on_hand + in_transit_res

    status = "NONE"
    if effective_stock < (threshold * 0.5):
        status = "CRITICAL-LOW"
    elif effective_stock < threshold:
        status = "LOW-STOCK"

    msg = f"Stock Monitor: Effective stock {effective_stock} vs Threshold {threshold} -> {status}"
    log_event("STOCK_MONITOR_EVENT", sku, msg)

    return {
        "effective_stock": effective_stock,
        "breach_status": status,
        "audit_trail": state['audit_trail'] + [msg]
    }
