AXS Natural Language Query System----------------

A multi-agent AI system that converts natural language questions into SQL queries and returns human-readable answers from a PostgreSQL database.

....Architecture....

Question → Schema Agent → SQL Generator → Retriever → Synthesizer → Answer

....Agents....

- *Schema Agent* — Identifies relevant tables and columns for the question
- *SQL Generator Agent* — Generates valid PostgreSQL SQL query using Groq LLM
- *Retriever Agent* — Executes query on PostgreSQL and returns raw results
- *Synthesizer Agent* — Converts raw results to natural language answer

....Tech Stack....

- FastAPI — REST API and Web Interface
- LangGraph — Multi-agent orchestration
- LangChain + Groq LLM — AI powered agents
- PostgreSQL — Relational database
- SQLAlchemy + pg8000 — Database connection
- Python 3.11

....Setup Instructions....

1. Install dependencies
pip install -r requirements.txt

2. Setup PostgreSQL
- Install PostgreSQL 16
- Create database named axs_db
- Run the table creation and data insertion SQL in pgAdmin

3. Update database.py
Replace password in DATABASE_URL with your PostgreSQL password

4. Update agents.py
Replace groq_api_key with your Groq API key from console.groq.com

5. Run server
python main.py

6. Open browser
http://localhost:8000

....Sample Questions to Try....

- How many customers do we have?
- What were total sales in 2023?
- Which employee has the highest salary?
- How many projects are active?
- Show all customers from Mumbai
- Which department has most employees?
- What is average employee salary?
- How many sales happened in Q1 2023?

....API Endpoint....

POST /ask
Input: question (string)
Output: answer, sql_query used, result rows

....API Examples....

*Request:*
POST http://localhost:8000/ask
Content-Type: application/json

{"question": "How many customers are from Mumbai?"}

*Response:*
{
  "question": "How many customers are from Mumbai?",
  "answer": "There are 2 customers from Mumbai — Rahul and Pooja.",
  "intermediate_steps": {
    "sql_query": "SELECT * FROM customers WHERE city = 'Mumbai'",
    "result_rows": {
      "columns": ["id", "name", "city"],
      "rows": [[1, "Rahul", "Mumbai"], [8, "Pooja", "Mumbai"]]
    }
  }
}
