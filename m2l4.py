import asyncio
from pprint import pprint

from dotenv import load_dotenv
from langchain.agents import create_agent, AgentState
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolRuntime
from langgraph.types import Command
from tavily import TavilyClient

load_dotenv()

tavily_client = TavilyClient()

class WeddingState(AgentState):
    destination: str
    origin: str
    guest_count: str
    genre: str

async def main():
    @tool
    def search_web(query: str):
        """Performs a web search using Tavily"""
        return tavily_client.search(query)

    @tool
    async def call_flight_subagent(runtime: ToolRuntime) -> str:
        """Tool to call the flight finding subagent"""
        origin = runtime.state["origin"];
        destination = runtime.state["destination"];
        resp = await flight_subagent.ainvoke({"messages": HumanMessage(content=f"Find flights from ${origin} to ${destination}")})
        return resp["messages"][-1]["content"]

    @tool
    def call_playlist_subagent(runtime: ToolRuntime) -> str:
        """Tool to call the playlist finding subagent"""
        genre = runtime.state["genre"]
        resp = playlist_subagent.invoke({"messages": HumanMessage(content=f"Find a music playlist information for the genre: {genre}")})
        return resp["messages"][-1]["content"]
    @tool
    def call_venue_subagent(runtime: ToolRuntime) -> str:
        """Tool to call the venue finding subagent"""
        dest = runtime.state["destination"];
        guest_count = runtime.state["guest_count"];
        resp = venue_subagent.invoke({"messages": HumanMessage(content=f"Find venues for ${guest_count} guests in ${dest}")})
        return resp["messages"][-1]["content"]
    @tool
    def updateState(dest: str, origin: str, guest_count: int, genre: str, runtime: ToolRuntime) -> str:
        """Update the state when you know all of the values: origin, destination, guest_count, genre.
            This tool must be called alone, without any other tool calls. It must complete and return to make,
            the information available to other tools."""
        return Command(update={
            
        })


    flight_mcp = MultiServerMCPClient({
        "travel_server": {
            "transport": "streamable_http",
            "url": "https://mcp.kiwi.com"
        }
    })
    flight_tools = await flight_mcp.get_tools()

    playlist_subagent = create_agent(model="gpt-5-nano",
                                     tools=[search_web],
                                     system_prompt="You can use a web search to find a playlist appropriate for a provided destination wedding")

    venue_subagent = create_agent(model="gpt-5-nano",
                                  tools=[search_web],
                                  system_prompt="You are an agent that finds a venue at the provided destination for a wedding")

    flight_subagent = create_agent(model="gpt-5-nano",
                                   tools=flight_tools,
                                   system_prompt="You are an agent that can find flight information")

    main_agent = create_agent(model="gpt-5-nano",
                              tools=[call_venue_subagent, call_flight_subagent, call_playlist_subagent],
                              state_schema=WeddingState,
                              checkpointer=InMemorySaver(),
                              system_prompt="You are a wedding coordinator that will ask for a destination for a wedding with a certain type of landscape. Use your available tools to find a venue, flight, and music playlist for the wedding")


    greeting = main_agent.invoke({"messages": [HumanMessage(content="Hello")]})
    pprint(greeting["messages"][1])
    user_request = "1"
    config: RunnableConfig = {"configurable": {"thread_id": "1"}}
    while user_request != "":
        user_request = input("Enter your response")
        for token, metadata in main_agent.stream({"messages": [HumanMessage(content=user_request)]},
                                                 stream_mode="messages",
                                                 config=config):
            if token.content:
                print(token.content, flush=True, end="")



if __name__ == "__main__":
    asyncio.run(main())
