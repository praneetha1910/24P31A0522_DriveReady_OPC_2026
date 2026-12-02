
import json
import logging

from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from tools import llm
from agents import (
    sales,
    marketing,
    owner_approval,
    operations,
    decline
)

log = logging.getLogger("team")


# TEAM STATE
class TeamState(TypedDict, total=False):
    message: str
    reply: str
    order: dict
    approved: bool
    invoice: str
    post: str
    done: list
    next: str


# SUPERVISOR DECISION MODEL
class Decision(BaseModel):
    next: Literal[
        "marketing",
        "sales",
        "operations",
        "FINISH"
    ]

    reason: str = Field(
        description="One short reason"
    )


# SUPERVISOR INSTRUCTIONS
SUPERVISOR_PROMPT = """
You manage the Sweet Crumbs team.
Choose who works next.

- marketing: the OWNER asks for a post, offer or promotion text
  (messages starting "Owner:").

- sales: a CUSTOMER asks a question or wants to order.

- operations: a complete order exists (has_order is true)
  and hasn't been processed.

- FINISH: the request has been fully handled.

Each worker acts at most once per request.
"""


decider = llm.with_structured_output(Decision)


# SUPERVISOR NODE
def supervisor(state: TeamState) -> dict:

    done = state.get("done", [])

    if "approved" in state:
        nxt, why = "FINISH", "order handled"

    elif "marketing" in done:
        nxt, why = "FINISH", "post drafted"

    elif "sales" in done and not state.get("order"):
        nxt, why = "FINISH", "customer answered"

    else:
        summary = {
            "message": state["message"],
            "done": done,
            "has_order": "order" in state
        }

        d = decider.invoke([
            ("system", SUPERVISOR_PROMPT),
            ("human", json.dumps(summary))
        ])

        nxt, why = d.next, d.reason

    log.info("supervisor -> %s (%s)", nxt, why)

    return {"next": nxt}


# ROUTING FUNCTION
def route(state: TeamState) -> str:
    return state["next"]


# APPROVAL ROUTING
def after_approval(state: TeamState) -> str:

    return (
        "operations"
        if state["approved"]
        else "decline"
    )


# BUILD LANGGRAPH
builder = StateGraph(TeamState)

for name, fn in [
    ("supervisor", supervisor),
    ("sales", sales),
    ("marketing", marketing),
    ("owner_approval", owner_approval),
    ("operations", operations),
    ("decline", decline)
]:
    builder.add_node(name, fn)


# START
builder.add_edge(START, "supervisor")


# SUPERVISOR ROUTING
builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "marketing": "marketing",
        "operations": "owner_approval",
        "FINISH": END
    }
)


# OWNER APPROVAL
builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)


# WORKERS REPORT BACK TO SUPERVISOR
for name in [
    "sales",
    "marketing",
    "operations",
    "decline"
]:
    builder.add_edge(name, "supervisor")


# COMPILE GRAPH
graph = builder.compile(
    checkpointer=InMemorySaver()
)
