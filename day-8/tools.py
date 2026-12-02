
import csv
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool
import chromadb

# Load environment variables
load_dotenv()

# Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

# Bakery menu and prices
MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80,
    "cappuccino": 150,
    "mexican pizza": 320,
    "cold coffee": 140
}

# Bakery opening hours
HOURS = {
    "Monday": "9 AM - 8 PM",
    "Tuesday": "9 AM - 8 PM",
    "Wednesday": "9 AM - 8 PM",
    "Thursday": "9 AM - 8 PM",
    "Friday": "9 AM - 8 PM",
    "Saturday": "9 AM - 8 PM",
    "Sunday": "10 AM - 6 PM"
}

# Frequently Asked Questions
FAQS = {
    "location": "Sweet Crumbs Home Bakery serves customers from its home bakery. Contact the owner for the exact address.",
    "delivery": "Please contact the owner to confirm delivery availability.",
    "pickup": "Customers can arrange pickup by providing their preferred date.",
    "payment": "Please contact the owner to confirm available payment methods.",
    "eggless": "Eggless options are available on selected bakery items. Please confirm while ordering.",
    "custom_cakes": "Contact the owner to discuss custom cake requirements.",
    "advance_order": "Please place cake orders in advance so the bakery can prepare them.",
    "cancellation": "Please contact the owner regarding order cancellation.",
    "freshness": "Bakery products are prepared with care and supplied fresh.",
    "bulk_orders": "For bulk orders, contact the owner directly.",
    "working_days": "The bakery operates throughout the week, subject to the listed opening hours.",
    "contact": "Please contact the bakery owner directly for assistance."
}

# Persistent ChromaDB client
client = chromadb.PersistentClient(path="data/chroma")

# Create or retrieve FAQ collection
faq = client.get_or_create_collection(
    name="sweet_crumbs_faq"
)

# Store FAQ documents
faq.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values())
)


# TOOL 1: Get menu price
@tool
def get_price(item: str) -> str:
    """Get the price of a bakery menu item."""
    item = item.lower().strip()

    if item in MENU:
        return f"{item.title()} costs Rs {MENU[item]}."

    return f"Sorry, {item} is not available on our menu."


# TOOL 2: Check opening hours
@tool
def is_open(day: str) -> str:
    """Check Sweet Crumbs bakery opening hours for a given day."""
    day = day.strip().capitalize()

    if day in HOURS:
        return f"Sweet Crumbs is open on {day}: {HOURS[day]}."

    return "Please provide a valid day of the week."


# TOOL 3: Search FAQs
@tool
def search_faq(question: str) -> str:
    """Search Sweet Crumbs frequently asked questions."""
    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = results.get("documents", [[]])[0]

    if not documents:
        return "Sorry, I couldn't find an answer. Please contact the owner."

    return "\n".join(documents)


# Save approved orders
def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Append one approved order to the orders file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "name", "item", "qty",
                "date", "eggless", "total"
            ]
        )

        if is_new:
            writer.writeheader()

        writer.writerow(order)
