from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from tools import search_flights, search_hotels, calculate_budget
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta
import os

load_dotenv()

# 1. Read System Prompt
with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT_BASE = f.read()

# 2. Define State
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# 3. Initialize LLM and Tools
tools_list = [search_flights, search_hotels, calculate_budget]

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL_ID", "llama-3.3-70b-versatile"), # fall back llama-3.3-70b-versatile
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.3,
)
llm_with_tools = llm.bind_tools(tools_list)

# 4. Agent Node (With Time Awareness)
def get_current_time_str():
    # UTC+7 for Indochina Time
    tz = timezone(timedelta(hours=7))
    now = datetime.now(tz)
    return now.strftime("%Y-%m-%d %H:%M:%S (UTC+7)")

def agent_node(state: AgentState) -> dict:
    """Main node: call LLM to decide next action."""
    messages = state["messages"]

    # Ensure SystemMessage is always at the beginning and updated with the actual time
    current_time_str = f"\n[System Status: Current time is {get_current_time_str()}. Use this information if asked about the actual date and time.]"
    dynamic_system_prompt = SYSTEM_PROMPT_BASE + current_time_str

    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=dynamic_system_prompt)] + messages
    else:
        # Update system prompt if it already exists to avoid time errors
        messages[0] = SystemMessage(content=dynamic_system_prompt)

    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

# 5. Build Graph with Memory Saver
builder = StateGraph(AgentState)

# Add nodes
builder.add_node("agent", agent_node)
tool_node = ToolNode(tools_list)
builder.add_node("tools", tool_node)

# Declare edges
builder.add_edge(START, "agent")                              # Start from agent
builder.add_conditional_edges("agent", tools_condition)      # agent → tools if tool_call, else → END
builder.add_edge("tools", "agent")                            # After tools → back to agent

# Integrate memory to maintain user context
memory_saver = MemorySaver()
graph = builder.compile(checkpointer=memory_saver)

# 6. Chat Loop (if run directly in Terminal)
if __name__ == "__main__":
    print("Travel Agent — Smart Travel Assistant")
    print("Type 'quit' or 'q' to exit")

    # Use hard thread to test memory through terminal
    config = {"configurable": {"thread_id": "terminal_session_1"}}

    while True:
        user_input = input("\nYou: ").strip()
        if not user_input: continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("\nTravel Agent: Goodbye! Wish you have a great trip!")
            break

        print("\nTravel Agent is thinking...")

        try:
            # Stream events to trace
            for event in graph.stream({"messages": [("human", user_input)]}, config=config):
                for node, values in event.items():
                    # Get the latest message
                    latest_msg = values["messages"][-1]
                    
                    if node == "agent":
                        if latest_msg.tool_calls:
                            for tc in latest_msg.tool_calls:
                                print(f"[Agent] Calling tool: {tc['name']}({tc['args']})")
                        else:
                            print(f"\nTravel Agent: {latest_msg.content}")
                    
                    elif node == "tools":
                        print(f"[Tools] Providing results from tool: {latest_msg.name}")

        except Exception as e:
            print(f"\n[System Error]: {e}")
            print("Please try again or check API connection.")
