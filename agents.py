from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from database import get_db_schema, execute_query
import json
from dotenv import load_dotenv
import os
load_dotenv()

def get_llm():
    return ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0,
        groq_api_key=os.getenv("GROQ_API_KEY")
    )

# ── Agent 1: Schema Agent ──────────────────────────────────────────
def schema_agent(question: str) -> dict:
    """Identifies relevant tables and columns for the question"""
    llm = get_llm()
    schema = get_db_schema()
    
    schema_text = ""
    for table, columns in schema.items():
        schema_text += f"\nTable: {table}\nColumns: {', '.join(columns)}\n"
    
    prompt = f"""You are a database schema expert.
Given this database schema:
{schema_text}

For this question: "{question}"

Identify the relevant tables and columns needed.
Respond with JSON only:
{{"relevant_tables": ["table1", "table2"], "relevant_columns": {{"table1": ["col1", "col2"]}}}}"""

    response = llm.invoke([HumanMessage(content=prompt)])
    
    try:
        text = response.content.strip()
        if "" in text:
            text = text.split("")[1].replace("json", "").strip()
        relevant_schema = json.loads(text)
    except:
        relevant_schema = {"relevant_tables": list(schema.keys()), "relevant_columns": {}}
    
    return {
        "question": question,
        "full_schema": schema,
        "relevant_schema": relevant_schema
    }

# ── Agent 2: SQL Generator Agent ──────────────────────────────────
def sql_generator_agent(state: dict) -> dict:
    """Generates SQL query from natural language question"""
    llm = get_llm()
    question = state["question"]
    schema = state["full_schema"]
    
    schema_text = ""
    for table, columns in schema.items():
        schema_text += f"\nTable: {table}\nColumns: {', '.join(columns)}\n"
    
    prompt = f"""You are a PostgreSQL expert.
Database schema:
{schema_text}

Generate a valid PostgreSQL SQL query for: "{question}"

Rules:
- Use only tables and columns from the schema
- Handle date filtering correctly
- Use proper JOINs when needed
- Respond with ONLY the SQL query, no explanation

SQL Query:"""

    response = llm.invoke([HumanMessage(content=prompt)])
    sql_query = response.content.strip()
    
    # Clean up SQL
    if "'''" in sql_query:
        parts = sql_query.split("'''")
        if len(parts) > 1:
            sql_query = parts[1].replace("sql", "").strip()
        else:
            sql_query = sql_query.replace("```", "").strip()
    
    state["sql_query"] = sql_query
    return state

# ── Agent 3: Retriever Agent ───────────────────────────────────────
def retriever_agent(state: dict) -> dict:
    """Executes SQL query and retrieves results"""
    sql_query = state.get("sql_query", "")
    
    if not sql_query:
        state["query_results"] = {"error": "No SQL query generated"}
        return state
    
    try:
        results = execute_query(sql_query)
        if not results["rows"]:
            state["query_results"] = {"message": "No records found", "columns": results["columns"], "rows": []}
        else:
            state["query_results"] = results
    except Exception as e:
        state["query_results"] = {"error": str(e)}
    
    return state

# ── Agent 4: Synthesizer Agent ─────────────────────────────────────
def synthesizer_agent(state: dict) -> dict:
    """Generates natural language answer from query results"""
    llm = get_llm()
    question = state["question"]
    results = state["query_results"]
    sql_query = state.get("sql_query", "")
    
    if "error" in results:
        state["final_answer"] = f"I encountered an error: {results['error']}. Please rephrase your question."
        return state
    
    if not results.get("rows"):
        state["final_answer"] = "No matching records were found for your query."
        return state
    
    prompt = f"""You are a helpful data analyst.
Question: "{question}"
SQL Query used: {sql_query}
Results: {json.dumps(results)}

Provide a clear, concise natural language answer based on the data.
Be specific with numbers and dates."""

    response = llm.invoke([HumanMessage(content=prompt)])
    state["final_answer"] = response.content.strip()
    return state