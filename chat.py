import os
import json
import arxiv
from typing import List, Any, Dict, TypedDict
from dotenv import load_dotenv
from anthropic import Anthropic
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from contextlib import AsyncExitStack
import asyncio
import nest_asyncio
from tools.tools_mapping import tools, execute_tool
from connect import Connect_MCP, ToolDefinition
# nest_asyncio.apply()

load_dotenv()

class ChatBot:

    def __init__(self, connect_mcp: Connect_MCP):
        #initialize MCP client and session objects
        self.exit_stack = AsyncExitStack()
        self.anthropic = Anthropic(api_key=os.environ["CLAUDE_API_KEY"])
        self.available_tools: List[ToolDefinition] = connect_mcp.available_tools
        self.tool_to_session: Dict[str, ClientSession] = connect_mcp.tool_to_session


    async def process_query(self, query):

        messages = [
            {"role": "user", "content": query}
        ]

        response = self.anthropic.messages.create(
            model = "claude-sonnet-4-5-20250929",
            messages = messages,
            tools = self.available_tools,
            max_tokens = 500,
        )

        process_query = True
        while process_query:
            assistant_content = []

            for content in response.content:
                print(f"Content type: {content.type}")
                if content.type == "text":
                    print(content.text)
                    assistant_content.append(content)
                    if len(response.content) == 1:
                        process_query = False

                elif content.type == 'tool_use':
                    assistant_content.append(content)
                    messages.append({"role": "assistant", "content": assistant_content})

                    tool_id = content.id
                    tool_Args = content.input
                    tool_name = content.name

                    print(f"Using tool: {tool_name} with args: {tool_Args}")
                    session = self.tool_to_session[tool_name]
                    result = await session.call_tool(tool_name, arguments=tool_Args)

                    messages.append({
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": tool_id,
                                "content": result.content
                            }
                        ]
                    })

                    response = self.anthropic.messages.create(
                        model="claude-sonnet-4-5-20250929",
                        messages=messages,
                        tools=self.available_tools,
                        max_tokens=500,
                    )

                    if len(response.content) == 1 and response.content[0].type == "text":
                        print(response.content[0].text)
                        process_query = False


    async def chat_loop(self):
        print("Welcome to the Research Paper Assistant Chatbot!")
        print("Type 'exit' to quit the chat.")

        while True:
            try:
                user_input = input("You: ").strip()
                if user_input.lower() == 'exit':
                    print("Exiting the chat. Goodbye!")
                    break
                await self.process_query(user_input)
            except Exception as e:
                print(f"An error occurred: {e}")
                continue

    async def cleanup(self):
        """Cleanup resources"""
        await self.exit_stack.aclose()

    

    







