import asyncio
import json

from callback_review import review_callback_delivery


async def run(status, rows):
    events = [event async for event in review_callback_delivery.stream(
        {"toolUseId": "giky-fixture", "input": {"http_status": status, "rows": rows}}, {}
    )]
    assert len(events) == 1
    result = events[0].tool_result
    assert result["toolUseId"] == "giky-fixture"
    assert "synthetic-private" not in json.dumps(result)
    return result["status"], result["content"][0]["json"]


async def verify():
    assert review_callback_delivery.tool_spec["name"] == "review_callback_delivery"
    assert set(review_callback_delivery.tool_spec["inputSchema"]["json"]["required"]) == {
        "http_status", "rows"
    }
    assert await run(200, []) == ("success", {
        "action": "no_delivery_records", "counts": {"dead": 0, "delivered": 0, "pending": 0},
        "unknown": 0
    })
    ok, mixed = await run(200, [
        {"state": "delivered", "id": "synthetic-private-id"},
        {"state": "pending", "url": "https://synthetic-private.invalid/callback"},
        {"state": "dead"},
    ])
    assert ok == "success" and mixed == {
        "action": "review_dead_deliveries", "counts": {"dead": 1, "delivered": 1, "pending": 1},
        "unknown": 0
    }
    assert (await run(200, [{"state": "pending"}]))[1]["action"] == "await_existing_delivery"
    assert (await run(200, [{"state": "delivered"}]))[1]["action"] == "confirm_recorded_deliveries"
    assert (await run(200, [{"state": []}]))[1]["action"] == "review_unknown_delivery_state"
    for code, action in {
        401: "credential_review", 404: "verify_existing_task_access",
        503: "preserve_task_for_service_recovery",
    }.items():
        assert await run(code, []) == ("error", {"action": action})
    print("Strands Agents 1.69.0 validated native callback delivery ToolResult outcomes in isolation.")


asyncio.run(verify())
