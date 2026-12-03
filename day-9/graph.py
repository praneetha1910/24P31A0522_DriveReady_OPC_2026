
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from agents import (
    sales,
    marketing,
    owner_approval,
    operations,
    decline
)


# ==========================================
# SWEET CRUMBS WORKFLOW STATE
# ==========================================

class BakeryState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str
    invoice: str
    post: str
    done: list


# ==========================================
# ROUTE CUSTOMER REQUESTS
# ==========================================

def route_request(state: BakeryState) -> str:

    message = state["message"].lower()

    marketing_keywords = [
        "instagram",
        "marketing",
        "social media",
        "promotional post",
        "diwali post",
        "advertisement"
    ]

    if any(word in message for word in marketing_keywords):
        return "marketing"

    return "sales"


# ==========================================
# ROUTE AFTER SALES
# ==========================================

def after_sales(state: BakeryState) -> str:

    if state.get("order"):
        return "owner_approval"

    return END


# ==========================================
# ROUTE AFTER OWNER APPROVAL
# ==========================================

def after_approval(state: BakeryState) -> str:

    if state.get("approved"):
        return "operations"

    return "decline"


# ==========================================
# BUILD GRAPH
# ==========================================

builder = StateGraph(BakeryState)

builder.add_node("sales", sales)
builder.add_node("marketing", marketing)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)


builder.add_conditional_edges(
    START,
    route_request,
    {
        "sales": "sales",
        "marketing": "marketing"
    }
)


builder.add_conditional_edges(
    "sales",
    after_sales,
    {
        "owner_approval": "owner_approval",
        END: END
    }
)


builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)


builder.add_edge("marketing", END)
builder.add_edge("operations", END)
builder.add_edge("decline", END)


# ==========================================
# COMPILE GRAPH
# ==========================================

graph = builder.compile(
    checkpointer=InMemorySaver()
)
