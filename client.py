import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


MCP_SERVER_URL = "http://127.0.0.1:8000/mcp"


async def main():
    # Connect to your running MCP server
    async with streamablehttp_client(MCP_SERVER_URL) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            # Start MCP handshake
            await session.initialize()

            # Ask server: "What tools do you have?"
            tools_response = await session.list_tools()

            print("Available tools:")
            for tool in tools_response.tools:
                print(f"- {tool.name}: {tool.description}")

            # Call your search_bank tool
            result = await session.call_tool(
                "search_bank",
                arguments={"query": "RUPALI"},
            )

            print("\nTool result:")
            print(result)


if __name__ == "__main__":
    asyncio.run(main())