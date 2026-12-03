
import os
import logging
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator
from langchain.agents import create_agent
from langgraph.types import interrupt

from tools import (
    llm,
    MENU,
    get_price,
    is_open,
    search_faq,
    save_order,
    send_email
)

log = logging.getLogger("team")


# ==========================================
# 1. ORDER MODEL
# ==========================================

class Order(BaseModel):
    name: str = Field(description="Customer's name")

    item: Literal[
        "plum cake",
        "chocolate cake",
        "vanilla cake",
        "black forest cake",
        "red velvet cake",
        "brownie",
        "cupcake",
        "donut"
    ]

    qty: int = Field(description="Order quantity", ge=1)
    date: str = Field(description="Customer's pickup date")
    eggless: bool = Field(description="Eggless preference")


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

        if "qty" not in order and "quantity" in order:
            order["qty"] = order["quantity"]

        if isinstance(order.get("item"), str):
            item_name = order["item"].lower().strip()

            if item_name.startswith("eggless "):
                order["eggless"] = True
                item_name = item_name.replace("eggless ", "", 1)

            order["item"] = item_name

        return {
            "complete": data.get("complete", False),
            "order": order
        }


# ==========================================
# 2. SALES AGENT
# ==========================================

SALES_PROMPT = """
You are the Sales and Customer Support Agent
for Sweet Crumbs Home Bakery.

Sweet Crumbs sells cakes, brownies, cupcakes and donuts.

Use these tools:
- get_price
- is_open
- search_faq

Never invent menu items, prices or business information.

For orders, collect:
1. Customer name
2. Menu item
3. Quantity
4. Pickup date
5. Eggless preference

Ask for missing details one at a time.
Only accept items available in the menu.
If an item is unavailable, explain politely.
Calculate the total using the menu price.
Tell customers that owner confirmation is required.
Keep replies friendly and under 60 words.
"""

sales_agent = create_agent(
    model=llm,
    tools=[get_price, is_open, search_faq],
    system_prompt=SALES_PROMPT
)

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
            Extract the Sweet Crumbs customer order.

            Required fields:
            name, item, qty, date, eggless.

            Valid menu items:
            plum cake, chocolate cake, vanilla cake,
            black forest cake, red velvet cake,
            brownie, cupcake, donut.

            Use item, not items.
            Use qty, not quantity.
            Use eggless as true or false.

            If any required detail is missing,
            return complete=false and order=null.

            Never invent missing information.

            Return JSON matching the OrderCheck schema.
            """
        ),
        ("human", state["message"])
    ])

    log.info("Order checker result: %s", check.model_dump())

    if check.complete and check.order:

        order = check.order.model_dump()

        if order["item"] not in MENU:
            return update

        order["total"] = MENU[order["item"]] * order["qty"]

        update["order"] = order

    return update


# ==========================================
# 3. MARKETING AGENT
# ==========================================

def marketing(state: dict) -> dict:

    post = llm.invoke([
        (
            "system",
            """
            You are the social media marketing agent
            for Sweet Crumbs Home Bakery.

            Create attractive and friendly Instagram posts.
            Sweet Crumbs sells cakes, brownies,
            cupcakes and donuts.

            Keep posts under 40 words.
            Do not invent discounts, prices or offers.
            """
        ),
        ("human", state["message"])
    ]).content

    log.info("Sweet Crumbs marketing post generated")

    return {
        "post": post,
        "reply": "Sweet Crumbs marketing draft:\n" + post,
        "done": state.get("done", []) + ["marketing"]
    }


# ==========================================
# 4. OWNER APPROVAL
# ==========================================

def owner_approval(state: dict) -> dict:

    decision = interrupt({
        "question": "Approve this Sweet Crumbs order?",
        "order": state["order"]
    })

    approved = str(decision).strip().lower() in ("yes", "y", "approve", "approved")

    log.info("Owner approval: approved=%s", approved)

    return {
        "approved": approved
    }


# ==========================================
# 5. OPERATIONS AGENT
# ==========================================

def operations(state: dict) -> dict:

    order = state["order"]

    save_order(order)

    invoice = (
        f"INVOICE - Sweet Crumbs Home Bakery\n"
        f"Customer: {order['name']}\n"
        f"Item: {order['item'].title()}\n"
        f"Quantity: {order['qty']}\n"
        f"Eggless: {'Yes' if order['eggless'] else 'No'}\n"
        f"Pickup Date: {order['date']}\n"
        f"Total: Rs {order['total']}"
    )

    owner_email = os.getenv("OWNER_EMAIL")

    if owner_email:
        send_email(
            owner_email,
            f"Sweet Crumbs Invoice: {order['name']} - Rs {order['total']}",
            invoice
        )
    else:
        log.warning("OWNER_EMAIL is missing; invoice email skipped")

    log.info("Sweet Crumbs order saved and invoiced")

    return {
        "invoice": invoice,
        "reply": f"Your order is confirmed, {order['name']}!\n\n{invoice}",
        "done": state.get("done", []) + ["operations"]
    }


# ==========================================
# 6. DECLINE ORDER
# ==========================================

def decline(state: dict) -> dict:

    log.info("Sweet Crumbs order declined")

    return {
        "reply": (
            "Sorry, your order could not be confirmed. "
            "Please contact Sweet Crumbs staff for assistance."
        )
    }
