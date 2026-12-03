
import logging
from typing import TypedDict, Literal

from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from agents import (
    sales,
    marketing,
    owner_approval,
    operations,
    decline
)

from tools import llm


log = logging.getLogger("team")


# ==========================================
# SHARED TEAM STATE
# ==========================================

class TeamState(TypedDict, total=False):

    message: str
    reply: str

    order: dict
    approved: bool

    invoice: str
    post: str

    done: list
    next: str


# ==========================================
# SUPERVISOR DECISION MODEL
# ==========================================

class Decision(BaseModel):

    next: Literal[
        "sales",
        "marketing",
        "FINISH"
    ] = Field(
        description="Which agent should handle the request"
    )


decider = llm.with_structured_output(
    Decision,
    method="json_mode"
)


# ==========================================
# SUPERVISOR AGENT
# ==========================================

def supervisor(state: TeamState) -> dict:

    done = state.get("done", [])

    if "sales" in done and state.get("order"):

        log.info(
            "Supervisor -> owner approval "
            "(Complete order is ready)"
        )

        return {
            "next": "owner_approval"
        }

    if "sales" in done:

        log.info(
            "Supervisor -> FINISH "
            "(No complete order)"
        )

        return {
            "next": "FINISH"
        }

    if "marketing" in done:

        log.info(
            "Supervisor -> FINISH "
            "(Marketing task completed)"
        )

        return {
            "next": "FINISH"
        }

    decision = decider.invoke([
        (
            "system",
            """
            You are the Supervisor Agent for
            Sweet Crumbs Home Bakery.

            Select the correct agent.

            Choose sales for:
            - Customer questions
            - Bakery menu questions
            - Cake and dessert prices
            - Customer orders
            - Bakery information
            - Pickup and delivery questions

            Choose marketing for:
            - Instagram posts
            - Promotional content
            - Social media captions
            - Bakery advertisements

            Choose FINISH only if no action is needed.

            Available choices:
            sales, marketing, FINISH.

            Return valid JSON matching the schema.

            Example:
            {"next": "sales"}
            """
        ),
        (
            "human",
            state["message"]
        )
    ])

    next_agent = decision.next

    log.info(
        "Supervisor -> %s",
        next_agent
    )

    return {
        "next": next_agent
    }


# ==========================================
# SUPERVISOR ROUTING
# ==========================================

def route_supervisor(state: TeamState):

    return state.get("next", "FINISH")


# ==========================================
# OWNER APPROVAL ROUTING
# ==========================================

def route_approval(state: TeamState):

    if state.get("approved") is True:

        log.info(
            "Owner approved -> operations"
        )

        return "operations"

    log.info(
        "Owner rejected -> decline"
    )

    return "decline"


# ==========================================
# BUILD MULTI-AGENT WORKFLOW
# ==========================================

workflow = StateGraph(TeamState)


workflow.add_node("supervisor", supervisor)
workflow.add_node("sales", sales)
workflow.add_node("marketing", marketing)
workflow.add_node("owner_approval", owner_approval)
workflow.add_node("operations", operations)
workflow.add_node("decline", decline)


# Starting point
workflow.add_edge(START, "supervisor")


# Supervisor routing
workflow.add_conditional_edges(
    "supervisor",
    route_supervisor,
    {
        "sales": "sales",
        "marketing": "marketing",
        "owner_approval": "owner_approval",
        "FINISH": END
    }
)


# Sales returns to supervisor
workflow.add_edge(
    "sales",
    "supervisor"
)


# Marketing finishes its task
workflow.add_edge(
    "marketing",
    END
)


# Owner approval routing
workflow.add_conditional_edges(
    "owner_approval",
    route_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)


# Operations and decline finish
workflow.add_edge(
    "operations",
    END
)

workflow.add_edge(
    "decline",
    END
)


# ==========================================
# COMPILE GRAPH WITH CHECKPOINTING
# ==========================================

memory = MemorySaver()

graph = workflow.compile(
    checkpointer=memory
)

log.info(
    "Sweet Crumbs multi-agent workflow initialized"
)
