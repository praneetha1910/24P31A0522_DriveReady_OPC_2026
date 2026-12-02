
import logging
import uuid
import sys
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
from langgraph.types import Command
from langgraph.errors import GraphRecursionError

# Fix Windows terminal encoding
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler("team.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)

from team import graph


print("\n===================================")
print("   SWEET CRUMBS MULTI-AGENT TEAM")
print("===================================")

print("\nType a customer message.")
print("Start with 'Owner:' for owner requests.")
print("Type 'quit' to stop.")

while True:

    msg = input("\nYou: ").strip()

    if msg.lower() == "quit":
        print("Thank you for visiting Sweet Crumbs!")
        break

    if not msg:
        continue

    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        },
        "recursion_limit": 15
    }

    try:

        result = graph.invoke(
            {
                "message": msg,
                "done": []
            },
            config
        )

        if "__interrupt__" in result:

            interrupt_data = result["__interrupt__"][0].value
            o = interrupt_data["order"]

            print("\n========== OWNER APPROVAL ==========")

            print(
                f"Customer: {o['name']}\n"
                f"Order: {o['qty']} x {o['item']}\n"
                f"Pickup: {o['date']}\n"
                f"Eggless: {o['eggless']}\n"
                f"Total: Rs {o['total']}"
            )

            decision = input("\nApprove this order? (yes/no): ")

            result = graph.invoke(
                Command(resume=decision),
                config
            )

        print("\nBot:", result.get("reply", "Request completed."))

    except GraphRecursionError:

        print(
            "\nBot: Sorry, that took longer than expected. "
            "The owner will reply personally."
        )

    except Exception:

        logging.getLogger("team").exception("error")

        print(
            "\nBot: Sorry, something went wrong. "
            "Please try again."
        )
