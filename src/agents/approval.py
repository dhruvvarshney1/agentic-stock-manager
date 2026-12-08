from src.graph.state import AgentState
from typing import Dict
from src.llm.provider import provider
from src.utils.logger import log_event

def approval_run(state: AgentState) -> Dict:
    tier = state.get('autonomy_tier', 'DRAFT')
    sku = state.get('sku')

    # We call the LLM here. I hope the prompt engineering works and it doesn't hallucinate!
    payload = state.get('justification_payload', {})
    if tier == 'DRAFT':
        reason = payload.get('reason', 'unknown')
        payload['narrative_hint'] = f"This order requires manual approval because the vendor status is {reason}."
        payload['narrative'] = provider.create_justification({"sku": sku, "reason": reason})

    msg = f"Approval: Finalized routing to {tier}"
    log_event("APPROVAL_EVENT", sku, msg)

    return {
        "autonomy_tier": tier,
        "justification_payload": payload,
        "audit_trail": state['audit_trail'] + [msg]
    }
