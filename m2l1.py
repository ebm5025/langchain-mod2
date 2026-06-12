from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import ToolRuntime
from pydantic.dataclasses import dataclass
from tavily import TavilyClient

from langchain.tools import tool, ToolRuntime

# %%
load_dotenv()
tavily_client = TavilyClient()

# %%

@dataclass
class ColorContext:
    favorite_color: str = "blue"
    least_favorite_color: str = "yellow"

@tool
def get_favorite_color(runtime: ToolRuntime) -> str:
    """Gets the favorite color"""
    return runtime.context.favorite_color

@tool
def get_least_favorite_color(runtime: ToolRuntime) -> str:
    """Gets the least favorite color"""
    return runtime.context.least_favorite_color

agent = create_agent(
    model="gpt-5-nano",
    tools=[get_favorite_color, get_least_favorite_color],
    context_schema=ColorContext
)

response = agent.invoke({
    "messages": [HumanMessage(content="What is my favorite color?")],
}, context=ColorContext())
pprint(response)

response = agent.invoke({
    "messages": [HumanMessage(content="What is my favorite color?")],
}, context=ColorContext(favorite_color="green"))
pprint(response)