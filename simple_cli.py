import os
import asyncio
import sys
import json
import argparse
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.text import Text
import uvloop
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio
from pydantic_ai.models.openai import OpenAIModel

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

console = Console()

def load_mcp_config(config_path="mcp_config.json"):
    """Load MCP server configurations from a JSON file."""
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config.get('mcpServers', {})
    except (json.JSONDecodeError, FileNotFoundError) as e:
        console.print(f"[bold red]Error loading MCP config: {e}[/bold red]")
        return {}

def initialize_mcp_servers(config):
    """Initialize MCP servers from configuration."""
    servers = []
    
    for name, server_config in config.items():
        command = server_config.get('command')
        args = server_config.get('args', [])
        env = server_config.get('env', {})
        
        if command:
            # Create environment dictionary that includes current environment plus config values
            server_env = os.environ.copy()
            server_env.update(env)
            
            server = MCPServerStdio(
                command,
                args,
                env=server_env if env else None
            )
            servers.append(server)
            console.print(f"[green]Initialized MCP server: {name}[/green]")
    
    return servers

async def initialize_agent(model_name="gpt-4o-mini"):
    """Initialize the agent with MCP servers from config."""
    model = OpenAIModel(model_name)
    
    # Load MCP server configurations
    mcp_config = load_mcp_config()
    
    if not mcp_config:
        console.print("[yellow]No MCP servers configured. Falling back to default servers.[/yellow]")
        fs_server = MCPServerStdio(
            'npx', 
            ["@modelcontextprotocol/server-filesystem", os.getcwd()]
        )  
        git_server = MCPServerStdio(
            "uv",
            ["--directory", os.getcwd(), "run", "mcp-server-git"]
        )
        mcp_servers = [fs_server, git_server]
        console.print("[green]Initialized default MCP servers: filesystem, git[/green]")
    else:
        # Initialize MCP servers from config
        mcp_servers = initialize_mcp_servers(mcp_config)
    
    # Create agent with configured servers
    agent = Agent(model, mcp_servers=mcp_servers)
    return agent

async def run_query(agent, servers, query):
    try:
        console.print(f"\n[dim]Running query: {query}[/dim]")
        with console.status("[bold green]Thinking..."):
            result = await agent.run(query)
        result_data = result.data
        console.print(Panel(Text(result_data), title="Result"))
        return True
    except Exception as e:
        console.print(Panel(Text(f"Error: {str(e)}", style="red")))
        return False

async def interactive_mode():
    """Run in interactive mode."""
    console.print(Panel(Text("MCP CLI", style="bold magenta"), subtitle="Press Ctrl+C to exit"))
    
    agent = await initialize_agent()
    
    # Start MCP servers once and keep them running
    async with agent.run_mcp_servers() as servers:
        console.print("[bold green]MCP servers started successfully[/bold green]")
        
        while True:
            try:
                query = Prompt.ask("\n[bold cyan]Query")
                if query.lower() in ["exit", "quit"]:
                    break
                    
                await run_query(agent, servers, query)
                
            except KeyboardInterrupt:
                console.print("\n[bold yellow]Exiting...[/bold yellow]")
                break
            except Exception as e:
                console.print(f"[bold red]Unexpected error: {str(e)}[/bold red]")
        
        console.print("[bold yellow]Shutting down MCP servers...[/bold yellow]")

async def single_query(query, model_name="gpt-4o-mini"):
    """Run a single query and exit."""
    agent = await initialize_agent(model_name)
    
    # Run the servers and agent for a single query
    async with agent.run_mcp_servers() as servers:
        await run_query(agent, servers, query)

def main():
    parser = argparse.ArgumentParser(description="MCP CLI - Query an agent with MCP servers")
    parser.add_argument("query", nargs="?", help="Query to run. If not provided, starts interactive mode.")
    parser.add_argument("--model", help="Model to use (default: gpt-4o-mini)", default="gpt-4o-mini")
    parser.add_argument("--config", help="Path to MCP config file (default: mcp_config.json)", default="mcp_config.json")
    
    args = parser.parse_args()
    
    if args.query:
        asyncio.run(single_query(args.query, args.model))
    else:
        asyncio.run(interactive_mode())

if __name__ == "__main__":
    main()