from LLM import llm
from state import LLmstate


def llm_summary(state:LLmstate) -> LLmstate:
    prompt = f"Give a briefy analysis about the weather of {state['city']} based on the weather condition {state['temp']}. Give a detail analysis about weather"
    response = llm.invoke(prompt)

    state['summary'] = response.content
    return state