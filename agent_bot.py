from typing import TypedDict,List
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph,START,END
from dotenv import load_dotenv

from langchain_groq import ChatGroq
import os
load_dotenv()

class AgentState(TypedDict):
    message:List[HumanMessage]

llm = ChatGroq(groq_api_key=os.getenv('GROQ_API_KEY '), model_name='qwen/qwen3-32b')


def process(state:AgentState)->AgentState:

    response = llm.invoke(state['message'])
    print(f"\n AI: {response.content}")
    return state
graph = StateGraph(AgentState)
graph.add_node("process",process)
graph.add_edge(START,"process")
graph.add_edge("process",END)
agent = graph.compile()
user_input = input("Enter your query: ")
while user_input!='Bye':
    agent.invoke({'message':[HumanMessage(content=user_input)]})
    user_input = input("Enter your query: ")