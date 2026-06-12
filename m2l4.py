import asyncio

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from tavily import TavilyClient

load_dotenv()

tavily_client = TavilyClient()

async def main():
    @tool
    def search_web(query: str):
        """Performs a web search using Tavily"""
        return tavily_client.search(query)

    @tool
    def call_flight_subagent(query: str):
        """Tool to call the flight finding subagent"""
        return flight_subagent.invoke(f"Find flight information for the following query: {query}")

    @tool
    def call_playlist_subagent(query: str):
        """Tool to call the playlist finding subagent"""
        return playlist_subagent.invoke(f"Find a music playlist information for the following destination: {query}")

    def call_venue_subagent(query: str):
        """Tool to call the venue finding subagent"""
        return venue_subagent.invoke(f"Find venue information for the following query: {query}")

    flight_mcp = MultiServerMCPClient({
        "connections": {
            "travel_server": {
                "transport": "streamable_http",
                "url": "https://mcp.kiwi.com"
            }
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
                              system_prompt="You are a wedding coordinator that will ask for a destination for a wedding with a certain type of landscape. Use your available tools to find a venue, flight, and music playlist for the wedding")


    greeting = main_agent.invoke({"messages": [HumanMessage(content="Hello")]})
    print(greeting["messages"])
    user_request = input()
    main_agent.invoke({"messages": [HumanMessage(content=user_request)]})

if __name__ == "__main__":
    asyncio.run(main())
