import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, select, text
from src.db.models import Inventory, BlueYonderPO, Notification, AuditLog, VendorApproval
from src.graph.workflow import build_graph
from langgraph.types import Command

engine = create_engine("sqlite:///poc.db")

st.set_page_config(page_title="Agentic Replenishment POC", layout="wide")

st.title("📦 Agentic Inventory-Replenishment POC")
st.markdown("Deterministic Core with LLM Prose Layer and HITL Guardrails")

menu = ["Dashboard", "Run Replenishment", "Approvals Queue", "Audit Log"]
choice = st.sidebar.selectbox("Navigation", menu)

# LangGraph is the brain of our AI agent. It uses states to remember things.
if "graph" not in st.session_state:
    st.session_state.graph = build_graph()

def get_data(query):
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)

if choice == "Dashboard":
    st.header("Inventory Overview")
    df_inv = get_data("SELECT * FROM inventory")
    st.dataframe(df_inv, use_container_width=True)

    st.header("Open POs (Blue Yonder)")
    df_po = get_data("SELECT * FROM blue_yonder_po")
    st.dataframe(df_po, use_container_width=True)

elif choice == "Run Replenishment":
    st.header("Trigger Replenishment Run")

    skus = get_data("SELECT sku FROM inventory")['sku'].tolist()
    selected_sku = st.selectbox("Select SKU", skus)

    if st.button("🚀 Start Agentic Workflow"):
        app = st.session_state.graph
        config = {"configurable": {"thread_id": selected_sku}}

        initial_state = {
            "sku": selected_sku,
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

        try:
            final_state = app.invoke(initial_state, config)

            if final_state.get('autonomy_tier') == 'DRAFT':
                st.warning(f"Workflow paused for {selected_sku}. Awaiting human approval in the Approvals Queue.")
            else:
                st.success(f"Workflow completed for {selected_sku}. Result: {final_state.get('autonomy_tier')}")
                st.json(final_state)
        except Exception as e:
            st.error(f"Error running workflow: {e}")

elif choice == "Approvals Queue":
    st.header("Pending PO Approvals")

    # Doing some cool AI agent reasoning here.
    # LangGraph is the brain of our AI agent. It uses states to remember things.
    # Doing some cool AI agent reasoning here.
    # LangGraph is the brain of our AI agent. It uses states to remember things.

    skus = get_data("SELECT sku FROM inventory")['sku'].tolist()
    pending_drafts = []

    app = st.session_state.graph
    for sku in skus:
        config = {"configurable": {"thread_id": sku}}
        snapshot = app.get_state(config)
        if snapshot.next == ("human_approval",):
            pending_drafts.append(sku)

    if not pending_drafts:
        st.info("No pending approvals.")
    else:
        for sku in pending_drafts:
            with st.expander(f"PO Draft for {sku}"):
                state = app.get_state({"configurable": {"thread_id": sku}}).values
                st.write(f"**Forecasted Qty:** {state.get('forecasted_qty')}")
                st.write(f"**Vendor:** {state.get('recommended_vendor')}")

                justification = state.get('justification_payload', {})
                st.info(f"**Justification:** {justification.get('narrative', 'No narrative available')}")

                col1, col2 = st.columns(2)
                if col1.button(f"✅ Approve {sku}", key=f"app_{sku}"):
                    app.invoke(Command(resume={"human_approved": True}), {"configurable": {"thread_id": sku}})
                    st.success(f"Approved {sku}!")
                    st.rerun()

                if col2.button(f"❌ Reject {sku}", key=f"rej_{sku}"):
                    app.invoke(Command(resume={"human_approved": False}), {"configurable": {"thread_id": sku}})
                    st.error(f"Rejected {sku}!")
                    st.rerun()

elif choice == "Audit Log":
    st.header("Immutable Audit Log")
    df_audit = get_data("SELECT * FROM audit_log ORDER BY id DESC")
    st.dataframe(df_audit, use_container_width=True)
