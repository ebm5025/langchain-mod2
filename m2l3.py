# %%


from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool

load_dotenv()

@tool
def square_root(x: float) -> float:
    """Returns the square root of a number."""
    return x ** 0.5

@tool
def square(x: float) -> float:
    """Returns the square of a number"""
    return x ** 2

# %%
from langchain.agents import create_agent
subagent_1 = create_agent(model="gpt-5-nano", tools=[square])

subagent_2 = create_agent(model="gpt-5-nano", tools=[square_root])


# %%
from langchain_core.tools import tool
from pprint import pprint
@tool
def call_subagent1(x: float) -> float:
    """Call subagent 1 to calculate the square root of a number"""
    subagent_1.invoke({"messages": [HumanMessage(content=f"Calculate the square root of {x}")]})

@tool
def call_subagent2(x: float) -> float:
    """Call subagent 2 to calculate the square of a number"""
    subagent_2.invoke({"messages": [HumanMessage(content=f"Calculate the square of {x}")]})

main_agent = create_agent(model="gpt-5-nano",
                          tools=[call_subagent1, call_subagent2],
                          system_prompt="You are a helpful agent who uses subagents to delegate math questions")

resp = main_agent.invoke({"messages": [HumanMessage(content=f"What is the square, and square_root of 4")]})

pprint(resp)
