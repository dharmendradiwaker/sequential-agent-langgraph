from langgraph.graph import StateGraph, START, END
from state import LLmstate
from functions.llm_summary import llm_summary
from functions.extract_weather import extract_weather
from functions.llm_query_classifier import llm_query_classifier


#Define graph state

graph = StateGraph(LLmstate)

#Adding nodes
graph.add_node("llm_query_classifier", llm_query_classifier)
graph.add_node("extract_weather", extract_weather)
graph.add_node("llm_summary", llm_summary)

#Adding Edges
graph.add_edge(START, "llm_query_classifier")
graph.add_edge("llm_query_classifier", "extract_weather")
graph.add_edge("extract_weather", "llm_summary")
graph.add_edge("llm_summary", END)


#Compile the graph

graph = graph.compile()