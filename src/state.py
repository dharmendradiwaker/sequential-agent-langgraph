from typing import TypedDict


class LLmstate(TypedDict):
    query: str
    city: str
    temp: int
    summary: str