from typing import TypedDict
from langgraph.graph import StateGraph


class AgentState(TypedDict):
    name:str
    age:int
    final:str

def first_node(state:AgentState)->AgentState:
    """First Node"""

    state['final'] = f"Hello {state['name']}"
    return state

def second_node(state:AgentState)->AgentState:
    """This is second node"""
    state['final'] = state['final'] + f"You are {state['age']} old!"
    return state

graph = StateGraph(AgentState)

graph.add_node('first_node',first_node)
graph.add_node('second_node',second_node)
graph.set_entry_point("first_node")
graph.add_edge('first_node','second_node')
graph.set_finish_point('second_node')
app = graph.compile()
result =app.invoke({'name':"basudev",'age':34})
print(result)

