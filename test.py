import os
import asyncio
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio

from pydantic_ai.models.openai import OpenAIModel
from pydantic_ai.models.anthropic import AnthropicModel

model = OpenAIModel("gpt-4o-mini")

# server = MCPServerStdio('npx', ['-y', '@pydantic/mcp-run-python', 'stdio'])  
fs_server = MCPServerStdio(
        'npx', 
        ["@modelcontextprotocol/server-filesystem", os.getcwd()]
        )  
git_server = MCPServerStdio(
        "uv",
        [ "--directory", os.getcwd(), "run", "mcp-server-git"]
        )

agent = Agent(model, mcp_servers=[fs_server, git_server])

async def main():
    async with agent.run_mcp_servers():
        result = await agent.run("whats in the current dir git repository")
    print(result.output)

if __name__ == "__main__":
    asyncio.run(main())
