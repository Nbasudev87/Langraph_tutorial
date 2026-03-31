from typing import TypedDict,List,Union
from langchain_core.messages import HumanMessage,AIMessage
from langgraph.graph import StateGraph,START,END
from dotenv import load_dotenv

from langchain_groq import ChatGroq
import os
load_dotenv()

class AgentState(TypedDict):
    message:List[Union[HumanMessage,AIMessage]]
model_name = 'openai/gpt-oss-safeguard-20b'
# model_name = 'qwen/qwen3-32b'
llm = ChatGroq(groq_api_key=os.getenv('GROQ_API_KEY '), model_name=model_name)


def process(state:AgentState)->AgentState:

    response = llm.invoke(state['message'])
    state['message'].append(AIMessage(content=response.content))
    print(f"\n AI: {response.content}")
    # print("Current State: ",state['message'])
    return state
graph = StateGraph(AgentState)
graph.add_node("process",process)
graph.add_edge(START,"process")
graph.add_edge("process",END)
agent = graph.compile()


conversion_history = []
user_input = input("Enter your query: ")
while user_input!='Bye':
    conversion_history.append(HumanMessage(content=user_input))
    response= agent.invoke({'message':[HumanMessage(content=user_input)]})
    conversion_history.append(AIMessage(content=response['message'][1].text))
    user_input = input("Enter your query: ")

with open("conversion_log.txt",'w', encoding='utf-8') as file:
    file.write("Your conversion log: \n")
    for message in conversion_history:
        if isinstance(message,HumanMessage):
            file.write(f"You  {message.content}\n")
        elif isinstance(message,AIMessage):
            file.write(f"AI: {message.content}\n")
    file.write("\n ***************************End Conversion*****************************\n")
