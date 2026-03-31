from typing import TypedDict,List
import random
from langgraph.graph import StateGraph,END


class AgentState(TypedDict):
    name:str
    number:List[int]
    counter:str

def greeting_node(state:AgentState)->AgentState:
    """This is greeting Node"""
    state['name'] = f"Hi there, {state['name']}"
    state['counter'] = 0
    return state

def random_node(state:AgentState)->AgentState:
    """This is random Node"""
    state['number'].append(random.randint(0,10))
    state['counter'] += 1
    return state
def should_contnue(state:AgentState)->AgentState:
    """This function decided what to do next"""
    if state['counter']<5:
        print('Entring Loop',state['counter'])
        return 'loop'
    else:
        return 'exit'

graph = StateGraph(AgentState)
graph.add_node("greeting",greeting_node)
graph.add_node("randam",random_node)

graph.add_edge("greeting","randam")

graph.add_conditional_edges(
    "randam",
    should_contnue,
    {
        "loop":"randam",
        "exit":END
    }
)

graph.set_entry_point("greeting")
app = graph.compile()


app.invoke({"name":"Basudev","number":[],"counter":-1})