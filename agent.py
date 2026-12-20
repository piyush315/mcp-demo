
import asyncio
import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


load_dotenv()

# OpenAI client
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# MCP server configuration
server_params = StdioServerParameters(
    command=sys.executable,
    args=["server.py"],
)


async def main():

    # 1. Start MCP server and connect client
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\nMCP SERVER CONNECTED!")

            # 2. Discover tools from MCP server
            mcp_tools = await session.list_tools()

            print("\nAVAILABLE MCP TOOLS:")

            for tool in mcp_tools.tools:
                print("-", tool.name)

            # 3. Convert MCP tools into OpenAI tool definitions
            openai_tools = []

            for tool in mcp_tools.tools:

                openai_tools.append({
                    "type": "function",
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.inputSchema,
                })

            print("\nAI AGENT READY!")

            # 4. User interaction loop
            while True:

                question = input("\nYou: ")

                if question.lower() in ["exit", "quit"]:
                    break

                # 5. Send question + available tools to OpenAI
                response = client.responses.create(
                    model="gpt-4o-mini",
                   instructions=(
                    "You are an intelligent IT Support AI Agent. "

                    "Understand the user's intent instead of "
                    "looking for exact title matches. "

                    "For ticket searches, identify the main issue "
                    "or problem mentioned by the user. "

                    "Search for all tickets related to that issue, "
                    "including tickets with similar wording. "

                    "For example, login issue should also match "
                    "login failed. Authentication problems may "
                    "also relate to login issues. "

                    "Always use search_tickets for issue-related searches. "

                    "Return ALL matching tickets regardless of status: "
                    "open, in_progress, or closed. "

                    "Never limit results to only the first matching ticket. "

                    "Never invent ticket information."
                ),


                    input=question,
                    tools=openai_tools,
                )

                # 6. Agent execution loop
                while True:

                    # Find tool calls requested by the LLM
                    tool_calls = [
                        item for item in response.output
                        if item.type == "function_call"
                    ]

                    # No more tool calls: final answer
                    if not tool_calls:
                        print("\nAgent:", response.output_text)
                        break

                    # Execute every requested MCP tool
                    tool_outputs = []

                    for tool_call in tool_calls:

                        print(
                            f"\nLLM REQUESTED TOOL: "
                            f"{tool_call.name}"
                        )

                        arguments = json.loads(
                            tool_call.arguments
                        )

                        print("Arguments:", arguments)

                        # Actual MCP tool execution
                        result = await session.call_tool(
                            tool_call.name,
                            arguments
                        )

                        # Convert MCP result into text
                        result_text = json.dumps([
                            item.model_dump(mode="json")
                            for item in result.content
                        ])

                        print("MCP RESULT:", result_text)

                        tool_outputs.append({
                            "type": "function_call_output",
                            "call_id": tool_call.call_id,
                            "output": result_text,
                        })

                    # 7. Send tool result back to OpenAI
                    response = client.responses.create(
                        model="gpt-4o-mini",
                        previous_response_id=response.id,
                        input=tool_outputs,
                        tools=openai_tools,
                    )


if __name__ == "__main__":
    asyncio.run(main())