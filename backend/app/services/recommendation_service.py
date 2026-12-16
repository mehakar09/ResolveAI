
from backend.app.services.context_builder import build_customer_context
from backend.app.services.semantic_search import search_policies


def generate_recommendation(ticket_id: int):

    # 1. Retrieve customer and ticket information
    context = build_customer_context(ticket_id)

    if not context:
        raise ValueError("Ticket or customer context not found.")

    # 2. Extract the ticket details
    ticket = context.get("ticket", {})

    subject = str(ticket.get("subject", "")).lower()
    description = str(ticket.get("description", "")).lower()

    question = f"{subject}. {description}"

    # 3. Retrieve and rerank relevant policies
    policy_chunks = search_policies(question, top_k=5)

    # 4. Prepare policy evidence
    evidence = []

    for chunk in policy_chunks:
        evidence.append({
            "policy_id": chunk.get("policy_id", "Unknown"),
            "section": chunk.get("section", "General"),
            "explanation": chunk.get("content", "")
        })

    # 5. Generate a baseline recommendation using rules
    text = question

    if any(word in text for word in ["damaged", "broken", "defective"]):
        action = "replacement"
        reason = "The customer has reported a potentially damaged or defective product."

    elif any(word in text for word in ["refund", "money back"]):
        action = "refund"
        reason = "The customer has requested a refund. Eligibility must be checked against the refund policy."

    elif any(word in text for word in ["cancel", "cancellation"]):
        action = "investigation"
        reason = "The cancellation request requires an order-status and policy eligibility check."

    elif any(word in text for word in ["late", "delayed", "not delivered"]):
        action = "investigation"
        reason = "The delivery issue requires checking the order's shipping status."

    else:
        action = "information_required"
        reason = "More information is needed before recommending a resolution."

    # 6. Return recommendation
    return {
        "ticket_id": ticket_id,
        "issue_summary": question,
        "recommended_action": action,
        "recommendation_reason": reason,
        "policy_evidence": evidence,
        "escalation_required": False,
        "escalation_reason": "No automatic escalation rule has been triggered.",
        "missing_information": [
            "Verify order details and policy eligibility before approving a resolution."
        ],
        "draft_customer_response": (
            "Thank you for contacting ShopSphere. "
            "We have reviewed your concern and are checking the relevant "
            "order details and company policies. Our support team will "
            "confirm the appropriate next steps."
        ),
        "generation_mode": "rule_based_offline"
    }
