#!/usr/bin/env python3
"""Test script to verify API compatibility with pydantic-ai 1.18.0"""

import asyncio
from pydantic_ai import Agent
from pydantic_ai.messages import ModelMessage


async def test_agent_iter():
    """Test the agent.iter() API used in cli.py"""
    print("Testing agent.iter() API...")
    agent = Agent('test')

    try:
        async with agent.iter("Hello") as agent_run:
            # Check if next_node exists
            if hasattr(agent_run, 'next_node'):
                print("  ✓ agent_run.next_node exists")
            else:
                print("  ✗ agent_run.next_node NOT found")
                return False

            # Check if next() method exists
            if hasattr(agent_run, 'next'):
                print("  ✓ agent_run.next() exists")
            else:
                print("  ✗ agent_run.next() NOT found")
                return False

            # Check if result exists
            if hasattr(agent_run, 'result'):
                print("  ✓ agent_run.result exists")
            else:
                print("  ✗ agent_run.result NOT found")
                return False

        # Check static method
        if hasattr(Agent, 'is_model_request_node'):
            print("  ✓ Agent.is_model_request_node() exists")
        else:
            print("  ✗ Agent.is_model_request_node() NOT found")
            return False

        print("  ✓ agent.iter() API compatible")
        return True
    except Exception as e:
        print(f"  ✗ Error testing agent.iter(): {e}")
        return False


async def test_run_stream():
    """Test the agent.run_stream() API used in simple_cli.py"""
    print("\nTesting agent.run_stream() API...")
    agent = Agent('test')

    try:
        async with agent.run_stream("Hello") as result:
            # Check if stream() method exists
            if hasattr(result, 'stream'):
                print("  ✓ result.stream() exists")
            else:
                print("  ✗ result.stream() NOT found")
                return False

            # Check if new_messages() method exists
            if hasattr(result, 'new_messages'):
                print("  ✓ result.new_messages() exists")
            else:
                print("  ✗ result.new_messages() NOT found")
                return False

        print("  ✓ agent.run_stream() API compatible")
        return True
    except Exception as e:
        print(f"  ✗ Error testing agent.run_stream(): {e}")
        return False


async def test_run():
    """Test the agent.run() API used in test.py"""
    print("\nTesting agent.run() API...")
    agent = Agent('test')

    try:
        result = await agent.run("Hello")

        # Check if output attribute exists
        if hasattr(result, 'output'):
            print("  ✓ result.output exists")
        else:
            print("  ✗ result.output NOT found")
            return False

        print("  ✓ agent.run() API compatible")
        return True
    except Exception as e:
        print(f"  ✗ Error testing agent.run(): {e}")
        return False


async def main():
    print("=" * 60)
    print("PydanticAI 1.18.0 API Compatibility Test")
    print("=" * 60)

    import pydantic_ai
    print(f"\nPydanticAI version: {pydantic_ai.__version__}\n")

    results = []
    results.append(await test_agent_iter())
    results.append(await test_run_stream())
    results.append(await test_run())

    print("\n" + "=" * 60)
    if all(results):
        print("✓ All API compatibility tests PASSED")
        print("=" * 60)
        return 0
    else:
        print("✗ Some API compatibility tests FAILED")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
