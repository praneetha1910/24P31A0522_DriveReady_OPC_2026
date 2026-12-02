
import logging
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator
from langchain.agents import create_agent
from langgraph.types import interrupt

from tools import (
    llm, MENU, get_price, is_open,
    search_faq, save_order
)

log = logging.getLogger("team")


# ==========================================
# STRUCTURED ORDER MODEL
# ==========================================

class Order(BaseModel):
    name: str = Field(description="Customer's first name")

    item: Literal[
        "plum cake",
        "chocolate cake",
        "cupcake"
    ]

    qty: int = Field(description="Order quantity", ge=1)

    date: str = Field(description="Customer's pickup date")

    eggless: bool = Field(
        description="True if customer requested eggless"
    )


class OrderCheck(BaseModel):
    complete: bool
    order: Optional[Order] = None

    @model_validator(mode="before")
    @classmethod
    def normalize_order(cls, data):

        if not isinstance(data, dict):
            return data

        data = data.copy()
        order = data.get("order")

        if not isinstance(order, dict):
            return data

        order = order.copy()

        # Convert items format into item format
        if "item" not in order and isinstance(order.get("items"), list):

            items = order["items"]

            if items:
                first_item = items[0]

                if isinstance(first_item, dict):

                    order["item"] = first_item.get("name")
                    order["qty"] = first_item.get("quantity")

                    attributes = first_item.get("attributes", [])

                    order["eggless"] = (
                        "eggless" in attributes
                    )

        # Convert quantity into qty
        if "qty" not in order and "quantity" in order:
            order["qty"] = order["quantity"]

        # Handle eggless in item name
        if isinstance(order.get("item"), str):

            item_name = order["item"].lower().strip()

            if item_name.startswith("eggless "):
                order["eggless"] = True
                item_name = item_name.replace(
                    "eggless ", "", 1
                )

            order["item"] = item_name

        data["order"] = order

        return data


# ==========================================
# AGENT 1: SALES AND CUSTOMER SUPPORT
# ==========================================

SALES_PROMPT = """
You are Sales & Support for Sweet Crumbs Home Bakery.

Use get_price, is_open and search_faq.
Never guess business information.

If the customer wants to order, collect:

1. Customer name
2. Menu item
3. Quantity
4. Pickup date
5. Eggless preference

Ask for missing information.

Only when all details are available:
- Calculate the total using the menu price.
- Tell the customer the owner will confirm the order.

Keep replies under 60 words.
"""

sales_agent = create_agent(
    model=llm,
    tools=[get_price, is_open, search_faq],
    system_prompt=SALES_PROMPT
)


# Structured output checker
checker = llm.with_structured_output(
    OrderCheck,
    method="json_mode"
)


def sales(state: dict) -> dict:

    result = sales_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": state["message"]
            }
        ]
    })

    update = {
        "reply": result["messages"][-1].content,
        "done": state.get("done", []) + ["sales"]
    }

    check = checker.invoke([
        (
            "system",
            """
            Extract the customer's order details.

            Return JSON matching OrderCheck.

            Required fields:
            name, item, qty, date, eggless.

            Item must be exactly one of:
            plum cake, chocolate cake, cupcake.

            Use item, not items.
            Use qty, not quantity.
            Use eggless as true or false.

            If any required detail is missing,
            return complete=false and order=null.

            Never invent missing information.
            """
        ),
        ("human", state["message"])
    ])

    log.info(
        "Order checker result: %s",
        check.model_dump()
    )

    if check.complete and check.order:

        customer_message = state["message"].lower()

        # Correct eggless preference from original message
        if "eggless" in customer_message:
            check.order.eggless = True

        o = check.order.model_dump()

        # Calculate order total
        o["total"] = MENU[o["item"]] * o["qty"]

        update["order"] = o

    log.info(
        "sales: order=%s",
        update.get("order")
    )

    return update


# ==========================================
# AGENT 2: MARKETING
# ==========================================

def marketing(state: dict) -> dict:

    post = llm.invoke([
        (
            "system",
            "You write short, warm Instagram posts for "
            "Sweet Crumbs Home Bakery. "
            "Under 40 words. Never invent prices "
            "or offers the owner didn't give."
        ),
        ("human", state["message"])
    ]).content

    log.info("marketing: draft post written")

    return {
        "post": post,
        "reply": "Draft post for you to review:\n" + post,
        "done": state.get("done", []) + ["marketing"]
    }


# ==========================================
# OWNER APPROVAL
# ==========================================

def owner_approval(state: dict) -> dict:

    decision = interrupt({
        "question": "Approve this order?",
        "order": state["order"]
    })

    approved = (
        str(decision).strip().lower() in ("yes", "y")
    )

    log.info(
        "owner_approval: approved=%s",
        approved
    )

    return {
        "approved": approved
    }


# ==========================================
# AGENT 3: OPERATIONS
# ==========================================

def operations(state: dict) -> dict:

    o = state["order"]

    # Save approved order
    save_order(o)

    # Generate invoice
    invoice = (
        f"INVOICE - Sweet Crumbs Home Bakery\n"
        f"{o['name']} - {o['qty']} x {o['item']}"
        f"{' (eggless)' if o['eggless'] else ''}"
        f" - pickup {o['date']}\n"
        f"Total: Rs {o['total']}"
    )

    log.info(
        "operations: saved and invoiced Rs %s",
        o["total"]
    )

    return {
        "invoice": invoice,
        "reply": f"Confirmed, {o['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"]
    }


# ==========================================
# DECLINE ORDER
# ==========================================

def decline(state: dict) -> dict:

    log.info("decline: owner said no")

    return {
        "reply": (
            "Sorry, we can't confirm this order right now. "
            "The owner will contact you shortly."
        )
    }
