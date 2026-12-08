from sqlalchemy import create_engine, select
from src.db.models import VendorMaster, VendorApproval
from src.graph.state import AgentState
from typing import Dict
from src.utils.logger import log_event

engine = create_engine("sqlite:///poc.db")

def vendor_checker_run(state: AgentState) -> Dict:
    sku = state['sku']
    qty = state['forecasted_qty']
    if qty == 0:
        msg = "Vendor Checker: Qty is 0, suppressing"
        log_event("VENDOR_CHECKER_SKIP", sku, msg)
        return {"autonomy_tier": "SUPPRESS", "recommended_vendor": None, "audit_trail": state['audit_trail'] + [msg]}

    with engine.connect() as conn:
        approvals = conn.execute(select(VendorApproval).where(VendorApproval.sku == sku)).all()

        if not approvals:
            msg = "Vendor Checker: No vendors found for SKU"
            log_event("VENDOR_CHECKER_ERROR", sku, msg)
            return {
                "autonomy_tier": "DRAFT",
                "recommended_vendor": None,
                "justification_payload": {"error": "no-approved-vendor"},
                "audit_trail": state['audit_trail'] + [msg]
            }

        for app in approvals:
            v_master = conn.execute(select(VendorMaster).where(VendorMaster.vendor_id == app.vendor_id)).first()
            if v_master.status == "APPROVED" and app.approval_status == "APPROVED" and qty >= app.moq:
                msg = f"Vendor Checker: Found approved vendor {app.vendor_id} and qty {qty} >= MOQ {app.moq}"
                log_event("VENDOR_CHECKER_EVENT", sku, msg)
                return {
                    "autonomy_tier": "AUTO_ISSUE",
                    "recommended_vendor": app.vendor_id,
                    "audit_trail": state['audit_trail'] + [msg]
                }

        best_app = approvals[0]
        reason = "below-MOQ" if qty < best_app.moq else "vendor-pending"
        msg = f"Vendor Checker: No auto-issue candidate. Rec DRAFT with {best_app.vendor_id} (Reason: {reason})"
        log_event("VENDOR_CHECKER_EVENT", sku, msg)
        return {
            "autonomy_tier": "DRAFT",
            "recommended_vendor": best_app.vendor_id,
            "justification_payload": {"reason": reason},
            "audit_trail": state['audit_trail'] + [msg]
        }
