from typing import Annotated,Sequence,TypedDict,List
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage,ToolMessage,SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph,START,END,add_messages
from langgraph.prebuilt import ToolNode
from langchain_groq import ChatGroq
import os

load_dotenv()

document_content = ""

class AgentState(TypedDict):
    messages:Annotated[Sequence[BaseMessage],add_messages]

@tool
def update(content:str)->str:
    """update document with the provided document"""
    global document_content
    document_content = content
    return f"Document has been update successfully! The current content is \n {document_content}"

@tool
def save(filename:str)->str:
    """
    save the current document to a text file and finsh the process
    Args:
        filename:Name for the text file
    """

    global document_content

    if not filename.endswith('.txt'):
        filename = f"{filename}.txt"
    try:
        with open(filename,'w') as file:
            file.write(document_content)
        print(f"\n Document has been save to {filename}")
        return f"\n Document has been save to {filename}"
    except Exception as e:
        return f"Error in saving document {e}"
    
tools = [update,save]

# model_name = 'openai/gpt-oss-safeguard-20b'
model_name = 'qwen/qwen3-32b'
llm = ChatGroq(groq_api_key=os.getenv('GROQ_API_KEY '),model_name=model_name)
model = llm.bind_tools(tools)

def our_agent(state:AgentState)->AgentState:
    systemprompt = SystemMessage(content=f"""
    You are Drafter, a helpfull writing assistant. You are going to help user update and modify documents.

        -If the user wants to update or modify content, use the 'update' tool with complte the updated content.
        -If the user wants to save and finsh you need to use 'save' tool.
        -Make sure to always show current document state after modifications.
    The current document content is :{document_content}
    """)
    if not state['messages']:
        user_input = input("I'm ready to help you update a document. what would you like to create?")
        user_message = HumanMessage(content=user_input)
    else:
        user_input = input("\n What would you like to do with the document? ")
        print(f"\n USER : {user_input}")
        user_message = HumanMessage(content=user_input)   
    all_message = [systemprompt] + list(state['messages']) + [user_message]

    response = model.invoke(all_message) 
    print(f"AI: {response.content}")
    if hasattr(response,"tool_calls") and response.tool_calls:
        print(f"USING TOOLS: {[tc['name'] for tc in response.tool_calls]}")
    return {"messages":list(state['messages']) + [user_message , response]}

def should_continue(state:AgentState)->AgentState:
    messages = state['messages']
    if not messages:
        return "continue"
    for message in reversed(messages):

        if (isinstance(message,ToolMessage) and "saved" in message.content.lower() and "document" in message.content.lower()):
            return "end"
    return "continue"

def print_messages(messages):
    if not messages:
        return 
    
    for message in messages[-3:]:
        if isinstance(message,ToolMessage):
            print(f"\n TOOL RESULT: {message.content}")


graph = StateGraph(AgentState)
graph.add_node("agent",our_agent)
graph.add_node("tools",ToolNode(tools))

graph.set_entry_point("agent")
graph.add_edge("agent","tools")
graph.add_conditional_edges(
    "tools",
    should_continue,
    {
        "continue":"agent",
        "end":END
    }
)

app =  graph.compile()

def run_document_agent():
    print(f"Drafter running!")
    state = {"messages":[]}
    for step in app.stream(state,stream_mode="values"):
        if "messages" in step:
            print_messages(step['messages'])
    
    print("Drafter finsh!!!")

if __name__== "__main__":
    run_document_agent()



























