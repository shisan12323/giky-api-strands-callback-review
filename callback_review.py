from strands import tool


READ_FAILURES = {
    401: "credential_review",
    404: "verify_existing_task_access",
    503: "preserve_task_for_service_recovery",
}
DELIVERY_STATES = frozenset({"delivered", "pending", "dead"})


@tool
def review_callback_delivery(http_status: int, rows: list[dict]) -> dict:
    """Review an already authorized Giky task callback delivery response.

    Args:
        http_status: Status from the existing task delivery status read.
        rows: The data array from a successful delivery response, or an empty
            list for an HTTP error. Only the delivery state is used.
    """
    if http_status != 200:
        payload = {"action": READ_FAILURES.get(http_status, "review_read_failure")}
        return {"status": "error", "content": [{"json": payload}]}

    counts = {name: 0 for name in sorted(DELIVERY_STATES)}
    unknown = 0
    for row in rows:
        state = row.get("state")
        if not isinstance(state, str) or state not in DELIVERY_STATES:
            unknown += 1
            continue
        counts[state] += 1

    if unknown:
        action = "review_unknown_delivery_state"
    elif counts["dead"]:
        action = "review_dead_deliveries"
    elif counts["pending"]:
        action = "await_existing_delivery"
    elif counts["delivered"]:
        action = "confirm_recorded_deliveries"
    else:
        action = "no_delivery_records"

    payload = {"action": action, "counts": counts, "unknown": unknown}
    return {"status": "success", "content": [{"json": payload}]}
