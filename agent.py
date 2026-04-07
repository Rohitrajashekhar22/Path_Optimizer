from langchain.agents import create_agent
from langchain_core.agents import AgentExecutor
from llm import llm
from tools import RouteOptimizerTool
from memory import memory

# Define tools
tools = [RouteOptimizerTool()]

# Create the agent
agent = create_agent(
    llm=llm,
    tools=tools,
    agent_type="zero-shot-react-description",
    memory=memory,
    verbose=True
)

# Create the executor
agent_executor = AgentExecutor.from_agent_and_tools(
    agent=agent,
    tools=tools,
    memory=memory,
    verbose=True,
    handle_parsing_errors=True
)