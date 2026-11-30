# Cafe Napoli – Agentic AI Workflow using LangGraph
----------------------------------------------------
# Project Overview
This project extends the Day 5 Cafe Napoli AI assistant by introducing a workflow-based architecture using LangGraph.

The system routes customer messages to specialized agents based on their intent.

# Technologies Used
- Python
- LangChain
- LangGraph
- Groq LLM
- ChromaDB
- Google Colab
- Google Sheets

# Workflow

Customer Message → Intent Classification → Conditional Routing

The system has three routes:

1. **FAQ Agent:** Handles menu prices, item availability and cafe-related questions.
2. **Order Agent:** Collects customer details and processes orders after confirmation.
3. **Other:** Handles greetings and unrelated messages.

# Main Concepts Implemented
- TypedDict State Management
- Structured Output Classification
- LangGraph Nodes and Edges
- Conditional Edges
- Workflow Compilation
- Graph Visualization
- Streaming and Testing

#Business Application

The system is designed to help Cafe Napoli manage customer enquiries and orders while providing a foundation for improving operational consistency.

# Testing

Tested customer messages involving:
- Menu price enquiries
- Food availability
- Order requests
- Greetings
- Uncertain or challenging questions

Test outputs are saved in `cafe_napoli_day6_tests.csv`.

#Future Improvements
- Conversation memory using LangGraph checkpointers.
- Human approval before sensitive business actions.
- Better handling of ambiguous customer requests.
- Deployment as a Cafe Napoli internal assistant.

# Learning Outcome

Through this project, I learned how to combine specialized AI agents with a conditional workflow using LangGraph.
