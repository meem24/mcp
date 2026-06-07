import asyncio
import json
import re

import ollama
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

MCP_SERVER_URL = "http://127.0.0.1:8000/mcp"
OLLAMA_MODEL = "qwen3:1.7b"


async def call_mcp_tool(tool_name: str, arguments: dict):
    async with streamablehttp_client(MCP_SERVER_URL) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments=arguments)
            return result.structuredContent


def extract_json(text: str) -> dict:
    """
    Extract JSON object from Qwen response.
    Handles cases where model adds extra explanation.
    """
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON found in model response:\n{text}")
    return json.loads(match.group(0))


async def main():
    user_question = input("Ask a question: ")

    tool_decision_prompt = f"""
You are an AI assistant that decides which MCP tool to call.

Available tool:
Name: search_bank
Description: Search banks by bank name or SWIFT/BIC code.
Arguments:
- query: bank name or SWIFT/BIC code

User question:
{user_question}

Return ONLY valid JSON in this exact format:
{{
  "tool": "search_bank",
  "arguments": {{
    "query": "bank name or swift code here"
  }}
}}
"""

    decision_response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "user", "content": tool_decision_prompt}
        ],
    )

    decision_text = decision_response["message"]["content"]
    decision = extract_json(decision_text)

    tool_name = decision["tool"]
    tool_args = decision["arguments"]

    print(f"\nAI decided to call tool: {tool_name}")
    print(f"Tool arguments: {tool_args}")

    tool_result = await call_mcp_tool(tool_name, tool_args)
    print("\nRAW TOOL RESULT:")
    print(json.dumps(tool_result, indent=2))

    final_answer_prompt = f"""You are answering questions using a database tool.

    IMPORTANT RULES:

    1. Use ONLY the tool result.
    2. Never use your own knowledge.
    3. If the result is empty, say:
       "No matching records were found in the database."
    4. Do not guess.
    5. Do not invent information.

User question:
{user_question}

Tool result:
{json.dumps(tool_result, indent=2)}

Answer the user clearly and briefly.
"""

    final_response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "user", "content": final_answer_prompt}
        ],
    )

    print("\nFinal answer:")
    print(final_response["message"]["content"])


if __name__ == "__main__":
    asyncio.run(main())