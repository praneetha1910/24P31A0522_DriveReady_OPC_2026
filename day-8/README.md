# 🍰 Sweet Crumbs – Multi-Agent AI Bakery Assistant

A multi-agent AI application designed to automate customer support, bakery order processing, marketing content generation, and owner approval for Sweet Crumbs Home Bakery.

Built using Python, LangChain, LangGraph, and Groq LLMs.

## 📌 Project Overview

Sweet Crumbs is an AI-powered bakery assistant that uses multiple specialized AI agents to handle everyday bakery operations.

Instead of relying on one chatbot for everything, the application uses a supervisor agent to coordinate different agents based on the customer's request.

The system supports customer interactions, structured order extraction, owner approval, invoice generation, and marketing content creation.

## 🎯 Key Features

### 1. Supervisor Agent
- Understands incoming customer requests.
- Determines which agent should handle each task.
- Coordinates the workflow between specialized agents.

### 2. Sales & Customer Support Agent
- Answers customer questions.
- Retrieves menu prices and bakery information.
- Collects customer name, item, quantity, pickup date, and eggless preference.
- Calculates order totals.

### 3. Marketing Agent
- Generates short promotional content.
- Creates Instagram-ready bakery posts.
- Helps the bakery maintain its online presence.

### 4. Owner Approval System
- Sends completed orders for owner approval.
- Allows the owner to approve or reject orders.
- Prevents unapproved orders from proceeding to operations.

### 5. Operations Agent
- Saves approved orders to a CSV file.
- Generates customer invoices.
- Maintains order records.

## 🏗️ System Architecture

```text
              Customer / Owner
                     |
                     v
              Supervisor Agent
                     |
          +----------+----------+
          |          |          |
          v          v          v
        Sales     Marketing   Operations
        Agent       Agent       Agent
          |          |          ^
          |          |          |
          v          v          |
      Order Data   Social Post  |
          |                     |
          v                     |
     Owner Approval ------------+
          |
          v
      Order Processing
          |
          v
     CSV + Invoice
```

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| LangChain | Building AI agents |
| LangGraph | Multi-agent workflow orchestration |
| Groq API | Large Language Model access |
| Pydantic | Structured order validation |
| CSV | Order record storage |
| Logging | Application activity tracking |

## 📁 Project Structure

```text
ai-first-class/
│
├── app.py              # Main application entry point
├── agents.py           # Sales, marketing and operations agents
├── team.py             # Supervisor and workflow orchestration
├── tools.py            # Business tools, menu and LLM setup
├── .env                # API key (not uploaded to GitHub)
├── .gitignore          # Files excluded from Git
├── README.md           # Project documentation
│
├── data/
│   └── orders.csv      # Saved customer orders
│
└── team.log            # Application execution logs
```

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-first-class
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### Step 3: Install Dependencies

Install the packages used by the project:

```bash
pip install langchain langchain-groq langgraph pydantic python-dotenv
```

If your `tools.py` uses additional packages, install those as well.

### Step 4: Configure the API Key

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Replace the placeholder with your own Groq API key.

**Important:** Never upload your `.env` file or expose your API key on GitHub.

### Step 5: Run the Application

```bash
python app.py
```

## 💬 Example Customer Interaction

**Customer:**

```text
I'm Priya, I want 1 chocolate cake for 26 Dec, eggless.
```

**System Workflow:**

1. Supervisor identifies the request as an order.
2. Sales Agent extracts the order details.
3. Pydantic validates the structured order.
4. System calculates the total price.
5. Owner receives an approval request.
6. After approval, Operations saves the order and generates an invoice.

**Example Output:**

```text
========== OWNER APPROVAL ==========

Customer: Priya
Order: 1 x chocolate cake
Pickup: 26 Dec
Eggless: True
Total: Rs 650

Approve this order? (yes/no): yes

Confirmed, Priya!

INVOICE - Sweet Crumbs Home Bakery
Priya - 1 x chocolate cake (eggless) - pickup 26 Dec
Total: Rs 650
```

## 🧪 Testing

The application was tested with:

- Customer order placement.
- Structured extraction of order details.
- Eggless preference detection.
- Menu price calculation.
- Owner approval workflow.
- Invoice generation.
- Order storage in CSV.

## 🔐 Security

- API keys are stored in environment variables.
- `.env` should be excluded from version control.
- Owner approval is required before order processing.
- Order details are validated before processing.

## 🚀 Future Improvements

- Streamlit-based graphical user interface.
- WhatsApp or Telegram customer integration.
- Real-time inventory tracking.
- Automated order notifications.
- Database integration.
- Customer order history.
- Online deployment.

## 👩‍💻 Author

**Lakshmi Praneetha Donepudi**

Computer Science Engineering Student | AI & Multi-Agent Systems

[GitHub](https://github.com/praneetha1910)

---

*This project was developed as part of a hands-on multi-agent AI application assignment to explore agent collaboration, workflow orchestration, structured outputs, and real-world business automation.*
