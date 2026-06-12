from pprint import pprint

from dotenv import load_dotenv
from langchain import messages
from langchain.messages import ToolMessage
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import (Command)
from langgraph.prebuilt import ToolRuntime

load_dotenv()

from langchain.agents import AgentState, create_agent


class CustomState(AgentState):
    favorite_color: str

@tool
def update_favorite_color(favoriteColor: str, runtime: ToolRuntime) -> Command:
    """Update favorite color"""
    return Command(update=
                   {"favorite_color": favoriteColor,
                    "messages": [ToolMessage("Tool called update favorite color", tool_call_id=runtime.tool_call_id)]})

@tool
def read_favorite_color(runtime: ToolRuntime) -> str:
    """Read favorite color"""
    try:
        return runtime.state["favorite_color"]
    except KeyError:
        return "No favorite color in state"

agent = create_agent(model="gpt-5-nano", tools=[update_favorite_color, read_favorite_color], checkpointer=InMemorySaver(),
                     state_schema=CustomState)

response = agent.invoke(
    {
        "messages": [HumanMessage(content="My favorite color is green")]
    },
    config={"configurable": { "thread_id": "1"}  }
)

pprint(response)

response = agent.invoke(
    {
        "messages": HumanMessage(content="What's my favorite color?")
    },
    config={"configurable": { "thread_id": "1"} }
)

pprint(response)