from langgraph.graph import StateGraph, END
from typing import TypedDict, Dict, Any
from agents import schema_agent, sql_generator_agent, retriever_agent, synthesizer_agent

# ── State ──────────────────────────────────────────────────────────
class QueryState(TypedDict):
    question: str
    full_schema: Dict
    relevant_schema: Dict
    sql_query: str
    query_results: Dict
    final_answer: str

# ── Build Graph ────────────────────────────────────────────────────
def build_pipeline():
    workflow = StateGraph(QueryState)

    # Add nodes
    workflow.add_node("schema_agent", schema_agent)
    workflow.add_node("sql_generator", sql_generator_agent)
    workflow.add_node("retriever", retriever_agent)
    workflow.add_node("synthesizer", synthesizer_agent)

    # Add edges
    workflow.set_entry_point("schema_agent")
    workflow.add_edge("schema_agent", "sql_generator")
    workflow.add_edge("sql_generator", "retriever")
    workflow.add_edge("retriever", "synthesizer")
    workflow.add_edge("synthesizer", END)

    return workflow.compile()

# ── Run Pipeline
def run_query(question: str) -> Dict[str, Any]:
    graph = build_pipeline()
    
    initial_state = {
        "question": question,
        "full_schema": {},
        "relevant_schema": {},
        "sql_query": "",
        "query_results": {},
        "final_answer": ""
    }
    
    result = graph.invoke(initial_state)
    
    return {
        "question": result["question"],
        "answer": result["final_answer"],
        "intermediate_steps": {
            "relevant_schema": result["relevant_schema"],
            "sql_query": result["sql_query"],
            "result_rows": result["query_results"]
        }
    }