from state import LLmstate
from LLM import llm


#Defining query classifier

def llm_query_classifier(state:LLmstate) -> LLmstate:
    query = state['query']
    prompt = f"identify the city name from user {query}. Return only city name. dont return anything except city name"

    response = llm.invoke(prompt)
    state['city'] = response.content.strip()
    return state