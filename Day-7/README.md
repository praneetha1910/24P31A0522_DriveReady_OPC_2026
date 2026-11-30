# Bakery Order Approval System – Human-in-the-Loop using LangGraph
-------------------------------------------------------------------
# Project Overview

This project demonstrates a human-in-the-loop AI workflow for a bakery order management system using LangGraph.

The application receives customer orders, extracts the required details using a Large Language Model (LLM), calculates the order amount, and asks the bakery owner for approval before confirming the order.

Only approved orders are saved to a CSV file.

# Technologies Used

- Python
- LangChain
- LangGraph
- Groq LLM
- Pydantic
- Python-dotenv
- CSV

# Bakery Menu

| Item | Price |
|---|---:|
| Plum Cake | Rs 500 |
| Chocolate Cake | Rs 650 |
| Cupcake | Rs 80 |

#Project Structure

```text
ai-first-class/
│
├── app.py
├── graph.py
├── tools.py
├── requirements.txt
├── .env
├── .gitignore
│
└── data/
    └── orders.csv
```

#Workflow

The application follows these steps:

1. **Customer Input:** The customer enters an order through the terminal.
2. **Sales Agent:** The LLM extracts the customer's name, item, quantity, pickup date, and eggless preference.
3. **Order Validation:** Pydantic validates the extracted order details.
4. **Price Calculation:** The system calculates the total amount based on the menu price and quantity.
5. **Owner Approval:** LangGraph pauses the workflow and asks the owner to approve or reject the order.
6. **Operations:** If approved, the order is saved to `data/orders.csv`.
7. **Decline:** If rejected, the system returns a rejection message without saving the order.

# Workflow Diagram

```text
Customer Message
       |
       v
   Sales Agent
       |
       v
 Structured Output
       |
       v
 Order Validation
       |
       v
 Price Calculation
       |
       v
 Owner Approval
       |
    /     \
   Yes     No
    |       |
    v       v
Operations Decline
    |       |
    v       v
 Save CSV  Rejected
```

# Human-in-the-Loop Implementation

The `interrupt()` function from LangGraph is used to pause the workflow and wait for the owner's decision.

- If the owner enters `yes`, the workflow continues to the Operations node.
- If the owner enters `no`, the workflow moves to the Decline node.
- `InMemorySaver` is used for checkpointing so the workflow can resume after approval.

## Installation and Setup

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate the virtual environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
```

### 5. Run the application

```bash
python app.py
```

Enter customer orders in the terminal. The owner can approve or reject each order by entering `yes` or `no`.

Enter `quit` to exit.

## Testing

The following test cases are used to check the workflow:

| Test Case | Expected Result |
|---|---|
| Valid plum cake order | Order details extracted and approval requested |
| Valid chocolate cake order | Total calculated correctly |
| Valid cupcake order | Total calculated correctly |
| Owner approves an order | Order saved in CSV |
| Owner rejects an order | Order not saved |
| Invalid menu item | Order validation fails |
| Quantity less than 1 | Order validation fails |

### Sample Customer Orders

**1. Valid Order**

```text
Hi, my name is Ravi. I want 2 chocolate cakes for 24 December. Eggless.
```

Expected total: Rs 1300.

**2. Owner Rejection**

Enter a valid bakery order and respond with:

```text
no
```

Expected result: The order is declined and not saved.

**3. Invalid
