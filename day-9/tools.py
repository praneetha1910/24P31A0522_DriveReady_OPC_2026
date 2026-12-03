
import os
import csv
import logging
import smtplib
from pathlib import Path
from email.message import EmailMessage

import gspread
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool

# ENVIRONMENT SETUP
load_dotenv()

log = logging.getLogger("team")

# LLM SETUP
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    groq_api_key=GROQ_API_KEY
)

# SWEET CRUMBS MENU
MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "vanilla cake": 550,
    "black forest cake": 700,
    "red velvet cake": 750,
    "brownie": 120,
    "cupcake": 80,
    "donut": 100
}

CAFE_HOURS = "Monday to Sunday, 10 AM to 8 PM"

FAQS = {
    "delivery": "Please contact Sweet Crumbs staff to confirm delivery availability.",
    "eggless": "Eggless options are available. Please mention your preference while ordering.",
    "payment": "Please contact staff for available payment methods.",
    "location": "Please contact Sweet Crumbs for the bakery location.",
    "menu": "We offer cakes, brownies, cupcakes and donuts.",
    "best sellers": "Our popular items include plum cake, chocolate cake and brownies."
}

# PRICE TOOL
@tool
def get_price(item: str) -> str:
    """Get the price of a Sweet Crumbs menu item."""
    item = item.lower().strip()

    if item in MENU:
        return f"{item.title()} costs Rs {MENU[item]}."

    return f"Sorry, {item} is not available on our menu."


# OPENING HOURS TOOL
@tool
def is_open() -> str:
    """Get Sweet Crumbs opening hours."""
    return f"Sweet Crumbs opening hours: {CAFE_HOURS}"


# FAQ TOOL
@tool
def search_faq(question: str) -> str:
    """Answer common Sweet Crumbs customer questions."""
    question = question.lower()

    for keyword, answer in FAQS.items():
        if keyword in question:
            return answer

    return "Please contact Sweet Crumbs staff for more information."


# CSV BACKUP
def save_order_csv(order: dict) -> None:
    Path("data").mkdir(exist_ok=True)

    file_path = Path("data/orders.csv")
    file_exists = file_path.exists()

    with open(file_path, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "name", "item", "qty",
                "date", "eggless", "total"
            ])

        writer.writerow([
            order["name"],
            order["item"],
            order["qty"],
            order["date"],
            order["eggless"],
            order["total"]
        ])


# GOOGLE SHEETS SETUP
gc = gspread.service_account(filename="credentials.json")
sheet = gc.open_by_key(os.environ["SHEET_ID"]).sheet1


def save_order(order: dict) -> None:
    """Save an approved order to Google Sheets with CSV backup."""

    row = [
        order["name"],
        order["item"],
        order["qty"],
        order["date"],
        order["eggless"],
        order["total"]
    ]

    try:
        sheet.append_row(row)
        log.info("Sheets: row added for %s", order["name"])

    except Exception:
        log.exception("Sheets failed; saving to CSV instead")
        save_order_csv(order)


# GMAIL SETUP
def send_email(to: str, subject: str, body: str) -> None:
    """Send an email using Gmail SMTP."""

    msg = EmailMessage()

    msg["From"] = os.environ["GMAIL_ADDRESS"]
    msg["To"] = to
    msg["Subject"] = subject

    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(
                os.environ["GMAIL_ADDRESS"],
                os.environ["GMAIL_APP_PASSWORD"]
            )

            server.send_message(msg)

        log.info("Gmail: sent '%s'", subject)

    except Exception:
        log.exception("Email failed")
