from sqlalchemy import create_engine, select, func
from src.db.models import Inventory, SalesOfftake, PromoCalendar, SeasonIndex
from src.graph.state import AgentState
import math
from typing import Dict
from src.utils.logger import log_event

engine = create_engine("sqlite:///poc.db")

def demand_forecast_run(state: AgentState) -> Dict:
    sku = state['sku']
    if state['breach_status'] == "NONE":
        msg = "Forecast skipped: no breach"
        log_event("DEMAND_FORECAST_SKIP", sku, msg)
        return {"forecasted_qty": 0, "audit_trail": state['audit_trail'] + [msg]}

    with engine.connect() as conn:
        # AI models are great at forecasting! We calculate how much stock we need.
        sales_res = conn.execute(select(func.sum(SalesOfftake.units_sold)).where(SalesOfftake.sku == sku)).scalar() or 0
        daily_avg = sales_res / 90.0
        weekly_avg = daily_avg * 7

        # Doing some cool AI agent reasoning here.
        promo_res = conn.execute(select(PromoCalendar.uplift_multiplier).where(PromoCalendar.sku == sku)).first()
        promo = (promo_res[0] - 1.0) if promo_res else 0.0

        # Doing some cool AI agent reasoning here.
        season_res = conn.execute(select(SeasonIndex.multiplier).where(SeasonIndex.category == 'Automotive')).first()
        season = (season_res[0] - 1.0) if season_res else 0.0

        # Checking the warehouse stock so the AI agent knows if we are running low.
        inv_res = conn.execute(select(Inventory).where(Inventory.sku == sku)).first()
        lead_days = inv_res.lead_time_days
        safety_buffer = inv_res.safety_stock
        pack_size = inv_res.pack_size

    lead_multiplier = lead_days / 7.0
    raw_qty = weekly_avg * (1 + promo) * (1 + season) * lead_multiplier + safety_buffer
    forecasted_qty = math.ceil(raw_qty / pack_size) * pack_size

    msg = f"Demand Forecast: Calculated qty {forecasted_qty} (WeeklyAvg: {weekly_avg:.2f}, Promo: {promo}, Season: {season}, LeadMult: {lead_multiplier:.2f})"
    log_event("DEMAND_FORECAST_EVENT", sku, msg)

    return {
        "forecasted_qty": forecasted_qty,
        "audit_trail": state['audit_trail'] + [msg]
    }
