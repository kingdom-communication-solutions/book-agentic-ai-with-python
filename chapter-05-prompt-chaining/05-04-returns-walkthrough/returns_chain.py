"""Helpers for the returns assistant project (Section 5.4, teaching edition).

The model extracts the request and drafts the reply; Python validates, matches the order and applies
the policy. No messages are sent, no refunds issued and no orders changed.
"""
import csv
import json
from datetime import date
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).resolve().parent
NOT_PROVIDED = "Not provided"


class Contract(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class ReturnRequest(Contract):
    order_number: str
    item: str
    return_reason: str


class Assessment(Contract):
    outcome: Literal["eligible", "not_eligible", "needs_review"]
    reason: str
    policy_rule: str


class Stop(Exception):
    """Raised when a case must stop before the policy assessment."""


def load_data():
    with (HERE / "return_requests.csv").open(encoding="utf-8", newline="") as f:
        requests = list(csv.DictReader(f))
    with (HERE / "orders.csv").open(encoding="utf-8", newline="") as f:
        orders = list(csv.DictReader(f))
    policy = json.loads((HERE / "return_policy.json").read_text(encoding="utf-8"))
    return requests, orders, policy


def structured_prompt(instructions, model):
    return (instructions + "\nReturn only JSON matching this schema, without Markdown fences:\n"
            + json.dumps(model.model_json_schema()))


def check_extraction(request, message):
    """Every extracted field is either 'Not provided' or occurs in the message."""
    lowered = message.lower()
    for field in ("order_number", "item", "return_reason"):
        value = getattr(request, field).strip()
        if not value:
            raise Stop(f"{field} is blank.")
        if value != NOT_PROVIDED and value.lower() not in lowered:
            raise Stop(f"{field} '{value}' does not occur in the message.")


def match_order(request, orders, request_date):
    """Return (order, elapsed_days) or raise Stop with a clarification reason."""
    if request.order_number == NOT_PROVIDED:
        raise Stop("Missing order number.")
    matches = [o for o in orders if o["order_number"] == request.order_number]
    if len(matches) != 1:
        raise Stop(f"No unique order {request.order_number}.")
    order = matches[0]
    if request.item == NOT_PROVIDED or request.item.lower() != order["item"].lower():
        raise Stop(f"Item '{request.item}' is not in order {order['order_number']}.")
    try:
        elapsed = (date.fromisoformat(request_date) - date.fromisoformat(order["delivered_date"])).days
    except ValueError:
        raise Stop("Missing or invalid date.") from None
    if elapsed < 0:
        raise Stop("Request date is before delivery.")
    return order, elapsed


CLARIFICATION = ("Thank you for your message. We could not match your request to an order yet. "
                 "Please reply with your order number and the item you would like to return.")

UNSUPPORTED_ACTIONS = ["refund has been processed", "refund has been issued", "we have refunded",
                       "label has been sent", "label is attached", "return has been completed",
                       "order has been changed", "order has been cancelled"]


def check_draft(draft, assessment):
    """Flag claimed actions, known promises and unsupported policy terms for human review."""
    lowered = draft.lower()
    found = [p for p in UNSUPPORTED_ACTIONS if p in lowered]
    # These are review flags, not a proof that every other sentence is supported.
    promises = [p for p in ("we will review", "get back to you", "please hold on",
                           "we will need to look into") if p in lowered]
    policy_terms = ["exchange"] if "exchange" in lowered else []
    return {"unsupported_actions": found, "promise_flags": promises,
            "policy_term_flags": policy_terms,
            "needs_attention": bool(found or promises or policy_terms)}


# Example extractions written for the book, so that Steps 3-4 can run offline without a model.
EXAMPLE_EXTRACTIONS = {
    "R01": {"order_number": "O1001", "item": "desk lamp", "return_reason": "I changed my mind"},
    "R02": {"order_number": "O1002", "item": "headphones", "return_reason": "I no longer need them"},
    "R03": {"order_number": NOT_PROVIDED, "item": "desk lamp", "return_reason": "I changed my mind"},
    "R04": {"order_number": "O1004", "item": "mug", "return_reason": "arrived damaged"},
    "R05": {"order_number": "O9999", "item": "desk lamp", "return_reason": "I changed my mind"},
    "R06": {"order_number": "O1001", "item": "headphones", "return_reason": "I changed my mind"},
    "R07": {"order_number": "O1007", "item": "notebook", "return_reason": "I no longer need it"},
    "R08": {"order_number": "O1008", "item": "speaker", "return_reason": "I changed my mind"},
}
