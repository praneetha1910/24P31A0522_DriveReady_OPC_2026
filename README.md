# 🍰 Sweet Crumbs – AI-Powered Home Bakery Assistant

## 📌 Project Overview

Sweet Crumbs is an AI-powered home bakery assistant designed to simplify bakery operations and improve communication between customers, staff, and the bakery owner.

It uses Large Language Models (LLMs) and a multi-agent workflow to handle customer enquiries, process cake orders, generate promotional content, and request owner approval before confirming orders.

## 🎯 Objectives

- Automate customer interactions and bakery enquiries.
- Help customers explore the menu and check prices.
- Collect and process bakery orders.
- Allow the owner to approve or decline orders.
- Save order details in Google Sheets.
- Send order notifications through email.
- Generate promotional content for social media.

## 🤖 AI Agents

The project uses specialized agents for different tasks:

| Agent | Responsibility |
|---|---|
| Sales Agent | Handles customer queries, menu information, and order collection. |
| Marketing Agent | Generates promotional content and social media posts. |
| Owner Approval Agent | Requests approval from the bakery owner. |
| Operations Agent | Saves approved orders and handles invoice and email notifications. |
| Decline Handler | Handles orders that are not approved. |
| Supervisor | Decides which workflow should handle the user's request. |

## ⚙️ Technologies Used

- **Python** – Core programming language
- **LangChain** – LLM integration and tools
- **LangGraph** – Agent workflow and routing
- **Groq API** – Large Language Model access
- **Pydantic** – Structured data validation
- **Telegram Bot API** – Customer interaction
- **Google Sheets API** – Order storage
- **Gmail SMTP** – Email notifications
- **python-dotenv** – Environment variable management

## 🔄 How the System Works

1. A customer sends a message through Telegram.
2. The Supervisor identifies the type of request.
3. The Sales Agent handles menu enquiries and order details, or the Marketing Agent creates promotional content.
4. If an order is collected, the Owner Approval Agent requests approval.
5. If approved, the Operations Agent saves the order and handles notifications.
6. If declined, the Decline Handler informs the customer.

## 📁 Project Structure

```text
ai-first-class/
│
├── agents.py
├── bot.py
├── team.py
├── graph.py
├── tools.py
├── requirements.txt
├── .env
├── credentials.json
│
├── data/
│   └── orders.csv
│
└── README.md
```

**Note:** `.env` and `credentials.json` are private configuration files and should not be uploaded to GitHub.

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-first-class
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
OWNER_CHAT_ID=your_telegram_chat_id
SHEET_ID=your_google_sheet_id
GMAIL_ADDRESS=your_gmail_address
GMAIL_APP_PASSWORD=your_gmail_app_password
OWNER_EMAIL=your_owner_email
```

### 6. Configure Google Sheets

- Create a Google Cloud project.
- Enable Google Sheets API and Google Drive API.
- Create a service account and download its JSON credentials.
- Save the file as `credentials.json` in the project root.
- Share your Google Sheet with the service account email.

### 7. Run the Telegram bot

```bash
python bot.py
```

Open your Telegram bot and send `/start` to begin.

## 🔐 Security

- API keys are stored in environment variables.
- Google service account credentials are kept private.
- Sensitive files are excluded using `.gitignore`.

## 🌱 Future Enhancements

- Customer order history and tracking.
- Persistent multi-turn conversations.
- Staff management and order status updates.
- Inventory and ingredient tracking.
- Payment integration.
- A web-based customer and owner dashboard.

## 👩‍💻 Developed As

An academic project exploring Agentic AI, LLM integration, workflow automation, and real-world business applications.

**Project:** Sweet Crumbs – AI-Powered Home Bakery Assistant
