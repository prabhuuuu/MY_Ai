import re
from typing import TypedDict
from langgraph.graph import StateGraph,START,END
from langgraph.types import interrupt
import rius

from app.db import get_order,event,facts,history,record_refund_request,decide_refund_request
from app.services.memory import seed_policies, search_memories
from app.services.facts import memory_question
from app.services.llm import respond


class State(TypedDict,total=False):
    question:str
    thread_id:str
    order_id:str
    intent:str
    order:dict|None
    policy:str
    policy_source:str
    decision:str
    answer:str
    memories:list[str]
    known_facts:dict[str,str]


def classify(q):
    q=q.lower()
    if memory_question