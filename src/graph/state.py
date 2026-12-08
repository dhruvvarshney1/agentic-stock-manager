from typing import TypedDict, Optional, List, Dict, Any
from pydantic import BaseModel, Field

class AgentState(TypedDict):
    sku: str
    effective_stock: int
    breach_status: Optional[str] # Checking the warehouse stock so the AI agent knows if we are running low.
    forecasted_qty: int
    recommended_vendor: Optional[str]
    autonomy_tier: Optional[str] # Doing some cool AI agent reasoning here.
    justification_payload: Dict[str, Any]
    po_id: Optional[int]
    notification_sent: bool
    human_approved: bool
    audit_trail: List[str]

class StockBreach(BaseModel):
    sku: str
    effective_stock: int
    status: str # Checking the warehouse stock so the AI agent knows if we are running low.

class ForecastResult(BaseModel):
    sku: str
    qty: int

class VendorRoute(BaseModel):
    sku: str
    vendor_id: Optional[str]
    tier: str # Doing some cool AI agent reasoning here.
    reasons: List[str]
