

import os
import uuid
from dotenv import load_dotenv
from langgraph.types import Command
from graph import graph

# Load and verify Groq API key
load_dotenv()

if os.getenv("GROQ_API_KEY"):
    print("Groq key loaded.")
else:
    print("Groq key is missing.")
    exit()

# Run the approval workflow
while True:
    msg = input("\nCustomer (or 'quit'): ").strip()

    if msg.lower() == "quit":
        break

    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    try:
        result = graph.invoke({"message": msg}, config)

        if "__interrupt__" in result:
            order = result["__interrupt__"][0].value["order"]

            print(
                f"OWNER, approve? {order['name']} · {order['qty']} x "
                f"{order['item']} · {order['date']} · "
                f"eggless={order['eggless']} · Rs {order['total']}"
            )

            answer = input("yes / no: ")

            result = graph.invoke(Command(resume=answer), config)

        print("Bot:", result["reply"])

    except Exception as e:
        print(
            "Bot: Sorry, I couldn't read that order. "
            "Please send name, item, quantity and date."
        )
        print("   (error:", e, ")")
